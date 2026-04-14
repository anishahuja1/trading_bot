import logging
import os

def setup_logger(name: str = "trading_bot") -> logging.Logger:
    """Sets up a structured logger that logs to file and console."""
    # Ensure the logs directory exists
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # Prevent adding multiple handlers if setup_logger is called multiple times
    if not logger.handlers:
        fmt = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # File handler — logs everything DEBUG and above
        fh = logging.FileHandler(os.path.join(log_dir, "trading_bot.log"))
        fh.setLevel(logging.DEBUG)
        fh.setFormatter(fmt)

        # Console handler — logs INFO and above
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        ch.setFormatter(fmt)

        logger.addHandler(fh)
        logger.addHandler(ch)
        
    return logger
