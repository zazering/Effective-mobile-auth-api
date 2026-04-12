import logging
import functools

logger = logging.getLogger('core')

def log_error_aspect(func):
    """
    Декоратор для автоматического логирования ошибок в сервисах.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(f"Error in function '{func.__name__}': {str(e)}", exc_info=True)
            raise e
    return wrapper
