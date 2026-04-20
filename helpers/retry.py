import time
import logging
from functools import wraps

logger = logging.getLogger(__name__)


class RetryExhaustedError(Exception):
    pass


def retry(veces: int = 3, espera: float = 2.0, excepciones: tuple = (Exception,)):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for intento in range(1, veces + 1):
                try:
                    return func(*args, **kwargs)
                except excepciones as e:
                    logger.warning(f"[retry] {func.__name__} — intento {intento}/{veces} falló: {e}")
                    if intento == veces:
                        logger.error(f"[retry] {func.__name__} — agotados todos los intentos")
                        raise RetryExhaustedError(f"{func.__name__} falló después de {veces} intentos — último error: {e}") from e
                    time.sleep(espera)
        return wrapper
    return decorator