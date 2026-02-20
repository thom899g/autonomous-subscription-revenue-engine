import logging
from functools import wraps
from typing import Callable, Any
from datetime import datetime

class Logger:
    """Handles logging for subscription operations."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)
        
    def log_method_entry(self, func: Callable) -> Callable:
        """Decorator to log method entry."""
        @wraps(func)
        def wrapper(*args, **kwargs):
            self.logger.info(f"Entering {func.__name__}()")
            return func(*args, **kwargs)
        return wrapper
    
    def log_method_exit(self, func: Callable) -> Callable:
        """Decorator to log method exit."""
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            self.logger.info(f"Exiting {func.__name__}()")
            return result
        return wrapper
    
    def log_error(self