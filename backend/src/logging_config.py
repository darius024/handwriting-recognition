"""
Logging Configuration for Handwriting Recognition Backend

Provides consistent logging across all modules.
"""

import os
import sys
import logging
from datetime import datetime
from pathlib import Path


# Create logs directory
LOGS_DIR = Path(__file__).parent.parent / "logs"
LOGS_DIR.mkdir(exist_ok=True)


def setup_logging(
    name: str = "handwriting",
    level: int = logging.INFO,
    log_to_file: bool = True,
    log_to_console: bool = True
) -> logging.Logger:
    """
    Set up logging with consistent formatting.
    
    Args:
        name: Logger name
        level: Logging level (DEBUG, INFO, WARNING, ERROR)
        log_to_file: Whether to log to file
        log_to_console: Whether to log to console
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Formatter
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Console handler
    if log_to_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # File handler
    if log_to_file:
        log_file = LOGS_DIR / f"{name}_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_logger(name: str = "handwriting") -> logging.Logger:
    """
    Get or create a logger with the given name.
    
    Args:
        name: Logger name (will be prefixed with 'handwriting.')
        
    Returns:
        Logger instance
    """
    full_name = f"handwriting.{name}" if not name.startswith("handwriting") else name
    
    # Check if logger already exists with handlers
    logger = logging.getLogger(full_name)
    if not logger.handlers:
        return setup_logging(full_name)
    
    return logger


# Default logger
logger = setup_logging("handwriting")
