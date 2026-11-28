from .config import CameraConfig, PreviewConfig


class Previewer:

    def __init__(self, camera_config: CameraConfig, preview_config: PreviewConfig):
        self.camera_config = camera_config
        self.preview_config = preview_config
        self._process = None
        self._latest_frame = None

    def start(self) -> None:
        """Start MJPEG camera capture."""
        ...

    def stop(self) -> None:
        """Stop preview and release the camera."""
        ...

    def is_running(self) -> bool:
        ...

    def get_latest_frame(self) -> bytes | None:
        """Return the latest complete JPEG frame."""
        ...

    def _read_frames(self) -> None:
        """Continuously extract JPEG frames."""
        ...

    def _build_command(self) -> list[str]:
        ...
