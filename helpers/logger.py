import logging
from pathlib import Path


def setup_logging(level=logging.INFO, log_file=None):
    """Configure console logging and optionally write logs to a file."""
    logger = logging.getLogger()
    logger.setLevel(level)

    # Avoid adding duplicate handlers if setup_logging() is called again.
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()

    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    if log_file is not None:
        file_path = Path(log_file)
        file_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(file_path, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger
