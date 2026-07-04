import logging
import sys

def setup_logger(name: str, log_level: str = "INFO") -> logging.Logger:
    """
    Sets up a structured logger with custom formatting.
    """
    logger = logging.getLogger(name)
    # Ensure log level is valid, fallback to INFO
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)
    logger.setLevel(numeric_level)
    
    if not logger.handlers:
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s:%(filename)s:%(lineno)d - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        
        # Output to stdout for Docker/container compatibility and local debugging
        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)
        
    return logger
