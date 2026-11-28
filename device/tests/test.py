"""Manual integration test for the physical camera."""

import logging
import time
from pathlib import Path
from uuid import uuid4

from camera.config import (CameraConfig, RecordingConfig)
from camera.recorder import Recorder


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] "
               "%(name)s: %(message)s",
    )

    recorder = Recorder(
        camera_config=CameraConfig(),
        recording_config=RecordingConfig(),
    )

    output_directory = (
            Path.home()
            / "zerodash-test"
            / uuid4().hex
    )

    try:
        recorder.start(output_directory)

        while True:
            recorder.check_health()

            print(
                f"Active clip: {recorder.active_clip()}",
                flush=True,
            )

            time.sleep(2)

    except KeyboardInterrupt:
        print("Stopping recording")

    finally:
        recorder.stop()


if __name__ == "__main__":
    main()
