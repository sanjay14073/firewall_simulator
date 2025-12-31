import logging
from logging.handlers import RotatingFileHandler

def get_logger():
    logger = logging.getLogger("firewall")
    logger.setLevel(logging.INFO)

    handler = RotatingFileHandler(
        "firewall.log",
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    handler.setFormatter(formatter)
    logger.addHandler(handler)

    return logger
