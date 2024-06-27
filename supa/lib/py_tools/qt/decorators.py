from typing import Any, Callable

from smks_core.logging import LOGGER
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.qt.dialogs.error_dialog import ErrorDialog


def notify_user(func: Callable) -> Any:
    """
    Decorator that displays a user notification for any raised exception.
    Filters any UserCancelledWarning exception and does not raise it.
    Args:
        func: callable function

    Returns:
        Any return value that func returns when executed.

    Raises:
        Any exception that is raised when executing func.
    """
    def inner(*args, **kwargs):
        LOGGER.debug(f"Applying 'notify_user' decorator to func: "
                     f"{func.__name__}...")
        try:
            func(*args, **kwargs)
        except UserCancelledWarning as e:
            print(str(e))
        except Exception as e:
            error_dialog = ErrorDialog(e)
            error_dialog.exec_()
            raise e
    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner
