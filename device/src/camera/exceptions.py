"""Camera subsystem exceptions."""


class CameraError(Exception):
    """Base exception for camera-related errors."""


class CameraUnavailableError(CameraError):
    """The camera or required executable is unavailable."""


class CameraBusyError(CameraError):
    """The camera is already in use."""


class RecordingError(CameraError):
    """The recording pipeline failed."""


class PreviewError(CameraError):
    """The preview pipeline failed."""


class InvalidCameraStateError(CameraError):
    """An invalid camera state transition was requested."""
