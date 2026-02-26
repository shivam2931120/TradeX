# yeh module logging configuration set karta hai
# sab logs file aur console pe dono jagah save honge

import logging
import os
from logging.handlers import RotatingFileHandler

# log directory aur file ka path define kar rahe hain
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
LOG_FILE = os.path.join(LOG_DIR, "trading.log")


def setup_logger(name: str = "trading_bot") -> logging.Logger:
    """
    Logger setup karta hai file aur console dono ke liye.

    Args:
        name: Logger ka naam

    Returns:
        Configured logger object
    """
    # agar logs folder nahi hai to bana do
    os.makedirs(LOG_DIR, exist_ok=True)

    # naya logger instance banate hain
    logger = logging.getLogger(name)

    # agar logger already configure ho chuka hai to dobara mat karo
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    # log format define kar rahe hain — timestamp | level | message
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # --- File Handler: rotating log file banata hai ---
    # maximum 5MB tak file, phir 3 backup files rakhega
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,  # 5 MB
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    # --- Console Handler: terminal pe bhi dikhaega ---
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)  # sirf warning aur upar console pe
    console_handler.setFormatter(formatter)

    # dono handlers logger mein add kar rahe hain
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


# global logger instance — poore project mein yahi use hoga
logger = setup_logger()
