import logging

logger = logging.getLogger(__name__)


def divide(title=None):
    line_length = 67
    logger.info("\n" + "-" * line_length + "\n")
    if title:
        padding = (line_length - len(title) - 2) // 2
        extra_dash = "-" if (line_length - len(title) - 2) % 2 != 0 else ""
        logger.info(f"{'-' * padding} {title} {'-' * padding}{extra_dash}")
        logger.info("\n" + "-" * line_length + "\n")
