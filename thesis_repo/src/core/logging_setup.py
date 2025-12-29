"""
===============================================================================
MODULE: logging_setup.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Last Modified:  2025-12-28
Status:         Complete

Purpose:
--------
Centralized logging configuration for the thermal transport research repository.
Provides consistent logging setup across all experiments and modules.

Usage:
------
from src.core.logging_setup import get_logger

logger = get_logger(__name__, log_dir="logs")
logger.info("Starting simulation")
logger.debug("Temperature value: 373.15 K")

===============================================================================
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional


def get_logger(
    name: str,
    log_dir: Optional[str] = None,
    level: int = logging.INFO,
    console_output: bool = True
) -> logging.Logger:
    """
    Creates and configures a logger with file and console handlers.

    This function sets up a logger that writes to both a file and the console,
    with timestamps and caller information. All log files are timestamped to
    prevent overwriting and ensure traceability.

    Parameters
    ----------
    name : str
        Name of the logger (typically __name__ from calling module)
    log_dir : str, optional
        Directory where log files will be saved. If None, only console logging
        is enabled. Default: None
    level : int, optional
        Logging level (logging.DEBUG, logging.INFO, logging.WARNING,
        logging.ERROR, logging.CRITICAL). Default: logging.INFO
    console_output : bool, optional
        If True, logs are also printed to console. Default: True

    Returns
    -------
    logger : logging.Logger
        Configured logger instance

    Notes
    -----
    Log file naming convention: log_YYYYMMDD_HHMMSS.log
    This ensures each run creates a unique log file for reproducibility.

    Log format includes:
    - Timestamp (YYYY-MM-DD HH:MM:SS)
    - Log level (INFO, DEBUG, WARNING, ERROR, CRITICAL)
    - Logger name (module name)
    - Message

    Examples
    --------
    >>> from src.core.logging_setup import get_logger
    >>> logger = get_logger(__name__, log_dir="01_experiments/test/logs")
    >>> logger.info("Experiment started")
    2025-12-28 14:30:22 - INFO - __main__ - Experiment started

    >>> # Console-only logging (for quick tests)
    >>> logger = get_logger(__name__)
    >>> logger.warning("No log file will be created")
    """
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Avoid adding duplicate handlers if logger already exists
    if logger.handlers:
        return logger

    # Create formatter
    formatter = logging.Formatter(
        fmt='%(asctime)s - %(levelname)s - %(name)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Console handler
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # File handler (if log_dir specified)
    if log_dir is not None:
        # Create log directory if it doesn't exist
        log_path = Path(log_dir)
        log_path.mkdir(parents=True, exist_ok=True)

        # Create timestamped log filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = log_path / f"log_{timestamp}.log"

        file_handler = logging.FileHandler(log_file, mode='w', encoding='utf-8')
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        # Log the log file location
        logger.info(f"Log file created: {log_file.absolute()}")

    return logger


def set_log_level(logger: logging.Logger, level: int) -> None:
    """
    Change the logging level of an existing logger.

    Useful for increasing verbosity during debugging without recreating
    the logger.

    Parameters
    ----------
    logger : logging.Logger
        Logger instance to modify
    level : int
        New logging level (logging.DEBUG, logging.INFO, etc.)

    Examples
    --------
    >>> logger = get_logger(__name__)
    >>> set_log_level(logger, logging.DEBUG)  # Enable debug messages
    """
    logger.setLevel(level)
    for handler in logger.handlers:
        handler.setLevel(level)


def close_logger(logger: logging.Logger) -> None:
    """
    Close all handlers associated with a logger.

    This function should be called at the end of an experiment to ensure
    all log data is flushed to disk and file handles are properly closed.

    Parameters
    ----------
    logger : logging.Logger
        Logger instance to close

    Examples
    --------
    >>> logger = get_logger(__name__, log_dir="logs")
    >>> # ... run experiment ...
    >>> close_logger(logger)  # Ensure all logs are saved
    """
    handlers = logger.handlers[:]
    for handler in handlers:
        handler.close()
        logger.removeHandler(handler)


# Module-level logger for this file
_module_logger = get_logger(__name__)
_module_logger.info("logging_setup module imported successfully")
