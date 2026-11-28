from dataclasses import dataclass
from enum import Enum


class CameraState(str, Enum):
    STOPPED = "stopped"
    STARTING = "starting"
    RECORDING = "recording"
    PREVIEW = "preview"
    STOPPING = "stopping"
    ERROR = "error"


@dataclass(frozen=True)
class CameraStatus:
    state: CameraState
    session_id: str | None = None
    active_clip: str | None = None
    started_monotonic: float | None = None
    error: str | None = None
