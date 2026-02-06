import asyncio
import inspect
import functools

from backend.base_service import BaseService


def log_exceptions(cls):
    """Class decorator to log exceptions in async methods defined on the class."""
    if not issubclass(cls, BaseService):
        raise TypeError("@log_exceptions can only be used on BaseService subclasses")

    for name, method in cls.__dict__.items():
        if inspect.iscoroutinefunction(method) and not name.startswith("_"):
            setattr(cls, name, _log_exceptions(method))

    return cls


def _log_exceptions(func):
    @functools.wraps(func)
    async def wrapper(self: BaseService, *args, **kwargs):
        try:
            return await func(self, *args, **kwargs)
        except asyncio.CancelledError:
            # Important: don't log task cancellation as an error
            raise
        except Exception:
            self.logger.exception(
                "Unhandled exception in %s.%s",
                type(self).__name__,
                func.__name__,
            )
            raise

    return wrapper
