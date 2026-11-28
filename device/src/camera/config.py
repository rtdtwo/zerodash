"""Camera subsystem configuration."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CameraConfig:
    executable: Path = Path("/usr/bin/rpicam-vid")
    ffmpeg_executable: Path = Path("/usr/bin/ffmpeg")
    camera_index: int = 0
    rotation: int = 0

    def __post_init__(self):
        if self.camera_index < 0:
            raise ValueError("Invalid camera index")

        if self.rotation not in (0, 180):
            raise ValueError("Rotation must be 0 or 180")


@dataclass(frozen=True)
class RecordingConfig:
    width: int = 1280
    height: int = 720
    fps: int = 30
    bitrate: int = 4_000_000
    segment_duration: int = 60
    keyframe_interval: int = 30
    startup_timeout: float = 15.0
    stall_timeout: float = 15.0
    shutdown_timeout: float = 5.0

    def __post_init__(self):
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Invalid resolution")

        if self.width % 2 or self.height % 2:
            raise ValueError("Resolution must be even")

        if self.fps <= 0 or self.bitrate <= 0:
            raise ValueError("Invalid encoding settings")

        if self.segment_duration <= 0:
            raise ValueError("Invalid segment duration")

        if self.keyframe_interval <= 0:
            raise ValueError("Invalid keyframe interval")

        if min(
                self.startup_timeout,
                self.stall_timeout,
                self.shutdown_timeout,
        ) <= 0:
            raise ValueError("Invalid timeout")


@dataclass(frozen=True)
class PreviewConfig:
    width: int = 640
    height: int = 360
    fps: int = 10
    quality: int = 75
    timeout_seconds: int = 300
    heartbeat_timeout: int = 15
