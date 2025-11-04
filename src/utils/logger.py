"""Logging system for the WeChat article scraper.

This module provides a centralized logging configuration using loguru.
It supports logging to both console and file with customizable levels and formatting.
"""

import sys
from pathlib import Path
from typing import Optional
from loguru import logger


class LoggerSetup:
    """Manages logging configuration for the application."""
    
    _initialized = False
    
    @classmethod
    def setup(cls, log_level: str = "INFO", log_file: Optional[str] = None) -> None:
        """Configure the logging system.
        
        Sets up loguru to output logs to both console and file with proper formatting.
        The log format includes timestamp, level, component name, and message.
        
        Args:
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            log_file: Path to the log file (optional). If provided, logs will be written to file.
        
        Example:
            >>> LoggerSetup.setup(log_level="INFO", log_file="./logs/scraper.log")
        """
        if cls._initialized:
            return
        
        # Remove default handler
        logger.remove()
        
        # Normalize log level
        log_level = log_level.upper()
        
        # Add console handler with colored output
        logger.add(
            sys.stderr,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{extra[component]}</cyan> | <level>{message}</level>",
            level=log_level,
            colorize=True,
        )
        
        # Add file handler if log file path is provided
        if log_file:
            log_path = Path(log_file)
            
            # Create log directory if it doesn't exist
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            logger.add(
                log_file,
                format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {extra[component]} | {message}",
                level=log_level,
                rotation="10 MB",  # Rotate when file reaches 10 MB
                retention="7 days",  # Keep logs for 7 days
                compression="zip",  # Compress rotated logs
                encoding="utf-8",
            )
        
        cls._initialized = True
    
    @classmethod
    def reset(cls) -> None:
        """Reset the logging configuration.
        
        This is primarily useful for testing purposes.
        """
        logger.remove()
        cls._initialized = False


def get_logger(component: str):
    """Get a logger instance for a specific component.
    
    Args:
        component: Name of the component (e.g., 'WeChatController', 'Scraper')
    
    Returns:
        A logger instance bound with the component name
    
    Example:
        >>> log = get_logger("URLManager")
        >>> log.info("Processing URL")
        # Output: 2025-11-03 10:30:45 | INFO     | URLManager | Processing URL
    """
    return logger.bind(component=component)


# Convenience function for quick setup
def setup_logging(log_level: str = "INFO", log_file: Optional[str] = None) -> None:
    """Convenience function to set up logging.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to the log file (optional)
    
    Example:
        >>> setup_logging(log_level="DEBUG", log_file="./logs/scraper.log")
    """
    LoggerSetup.setup(log_level=log_level, log_file=log_file)
