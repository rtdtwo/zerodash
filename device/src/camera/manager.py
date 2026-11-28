from .config import (
    CameraConfig,
    RecordingConfig,
    PreviewConfig,
)
from .models import CameraState, CameraStatus
from .previewer import Previewer
from .recorder import Recorder


class CameraManager:

    def __init__(self, camera_config: CameraConfig, recording_config: RecordingConfig, preview_config: PreviewConfig):
        self._state = CameraState.STOPPED
        self._recorder = Recorder(camera_config, recording_config)
        self._previewer = Previewer(camera_config, preview_config)

    def start_recording(self) -> None:
        ...

    def start_preview(self) -> None:
        ...

    def stop_preview(self) -> None:
        ...

    def heartbeat(self) -> None:
        ...

    def get_status(self) -> CameraStatus:
        ...

    def check_health(self) -> None:
        ...

    def shutdown(self) -> None:
        ...
