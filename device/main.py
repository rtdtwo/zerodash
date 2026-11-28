"""ZeroDash application entry point."""

import logging

logger = logging.getLogger(__name__)


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

    logger.info("Starting ZeroDash")

    # Load configuration
    # Initialize storage manager
    # Initialize camera manager
    # Initialize health monitor
    # Initialize IPC server
    # Register signal handlers
    # Start recording
    # Run supervision loop
    # Gracefully shut down

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
