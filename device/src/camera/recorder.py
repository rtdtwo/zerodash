"""Continuous camera recording and video segmentation."""

import logging
import subprocess
import time
from pathlib import Path

from .config import CameraConfig, RecordingConfig
from .exceptions import CameraBusyError, CameraUnavailableError, RecordingError

logger = logging.getLogger(__name__)


class Recorder:

    def __init__(self, camera_config: CameraConfig, recording_config: RecordingConfig) -> None:
        self.camera_config = camera_config
        self.recording_config = recording_config

        self._camera_process: subprocess.Popen | None = None
        self._ffmpeg_process: subprocess.Popen | None = None

        self._output_directory: Path | None = None
        self._started_at: float | None = None
        self._last_progress: float | None = None
        self._last_signature: tuple | None = None

    def _build_camera_command(self) -> list[str]:
        camera = self.camera_config
        config = self.recording_config

        return [
            str(camera.executable),
            "--camera", str(camera.camera_index),
            "--timeout", "0",
            "--nopreview",
            "--codec", "h264",
            "--profile", "baseline",
            "--width", str(config.width),
            "--height", str(config.height),
            "--framerate", str(config.fps),
            "--bitrate", str(config.bitrate),
            "--intra", str(config.keyframe_interval),
            "--rotation", str(camera.rotation),
            "--inline",
            "--output", "-",
        ]

    def _build_ffmpeg_command(self, output_directory: Path) -> list[str]:
        config = self.recording_config

        # Generate timestamps for the raw H.264 stream.
        timestamp_filter = (
            f"setts=pts=N/({config.fps}*TB):"
            f"dts=N/({config.fps}*TB):"
            f"duration=1/({config.fps}*TB)"
        )

        return [
            str(self.camera_config.ffmpeg_executable),
            "-hide_banner",
            "-loglevel", "warning",
            "-nostdin",
            "-n",

            # Input
            "-f", "h264",
            "-framerate", str(config.fps),
            "-i", "pipe:0",

            # Video stream copy
            "-map", "0:v:0",
            "-an",
            "-c:v", "copy",
            "-bsf:v", timestamp_filter,

            # Segment configuration
            "-f", "segment",
            "-segment_time", str(config.segment_duration),
            "-segment_format", "mpegts",
            "-reset_timestamps", "1",
            "-flush_packets", "1",

            str(output_directory / "clip_%09d.ts"),
        ]

    def start(self, output_directory: Path) -> None:
        """Start continuous recording."""

        if self._camera_process is not None or self._ffmpeg_process is not None:
            raise CameraBusyError("Recording pipeline already initialized")

        for executable in (self.camera_config.executable, self.camera_config.ffmpeg_executable):
            if not executable.is_file():
                raise CameraUnavailableError(f"Executable not found: {executable}")

        output_directory = output_directory.resolve()
        output_directory.mkdir(parents=True, exist_ok=True)

        if any(output_directory.glob("clip_*.ts")):
            raise RecordingError("Recording directory must be empty")

        self._output_directory = output_directory
        self._started_at = time.monotonic()
        self._last_progress = self._started_at
        self._last_signature = None

        try:
            self._camera_process = subprocess.Popen(
                self._build_camera_command(),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=None,
                shell=False,
            )

            try:
                self._ffmpeg_process = subprocess.Popen(
                    self._build_ffmpeg_command(
                        output_directory
                    ),
                    stdin=self._camera_process.stdout,
                    stdout=subprocess.DEVNULL,
                    stderr=None,
                    shell=False,
                )
            finally:
                if self._camera_process.stdout is not None:
                    self._camera_process.stdout.close()

        except OSError as exc:
            self.stop()
            raise RecordingError("Unable to start recording pipeline") from exc

        logger.info(
            "Recording pipeline started: %s",
            output_directory,
        )

    def is_running(self) -> bool:
        """Return whether both subprocesses are alive."""
        return (self._camera_process is not None and self._ffmpeg_process is not None
                and self._camera_process.poll() is None and self._ffmpeg_process.poll() is None)

    def active_clip(self) -> Path | None:
        """Return the newest clip in the running session."""

        if self._output_directory is None:
            return None

        if self._ffmpeg_process is None or self._ffmpeg_process.poll() is not None:
            return None

        return max(
            self._output_directory.glob("clip_*.ts"),
            default=None,
        )

    def check_health(self) -> None:
        """Detect subprocess failures and stalled output."""

        if not self.is_running():
            raise RecordingError("Recording pipeline is not running")

        now = time.monotonic()
        clip = self.active_clip()

        if clip is not None:
            try:
                size = clip.stat().st_size
                signature = (clip.name, size)

                if size > 0 and signature != self._last_signature:
                    self._last_signature = signature
                    self._last_progress = now

            except FileNotFoundError:
                pass

        if self._last_signature is None:
            if now - self._started_at > self.recording_config.startup_timeout:
                raise RecordingError("No video produced during startup")

        elif now - self._last_progress > self.recording_config.stall_timeout:
            raise RecordingError("Recording output has stalled")

    @staticmethod
    def _stop_process(process: subprocess.Popen | None, timeout: float, drain: bool = False) -> None:
        """Stop a process, escalating if necessary."""

        if process is None:
            return

        if process.poll() is not None:
            return

        if not drain:
            process.terminate()

        try:
            process.wait(timeout=timeout)

        except subprocess.TimeoutExpired:
            process.terminate()

            try:
                process.wait(timeout=timeout)

            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

    def stop(self) -> None:
        """Stop capture and allow FFmpeg to flush its output."""

        timeout = self.recording_config.shutdown_timeout

        try:
            # Stop the producer first.
            self._stop_process(self._camera_process, timeout)

        finally:
            # FFmpeg receives EOF and drains remaining video.
            self._stop_process(self._ffmpeg_process, timeout, drain=True)

            self._camera_process = None
            self._ffmpeg_process = None
            self._started_at = None
            self._last_progress = None
            self._last_signature = None

        logger.info("Recording pipeline stopped")
