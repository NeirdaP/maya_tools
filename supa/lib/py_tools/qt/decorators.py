from smks_core.logging import LOGGER
import traceback
from . import smart_dialogs
from .exceptions import UserCancelledWarning


def notify_user(func):
    """Decorator that allows user notification for any raise exception.
    :rtype: object
    """

    def inner(*args, **kwargs):
        LOGGER.debug(
            "Applying 'notify_user' decorator to func: {}...".format(
                func.__name__))
        try:
            func(*args, **kwargs)
        except UserCancelledWarning as e:
            print(str(e))
            # traceback.print_exc()
            # error_dialog = smart_dialogs.InfoDialog(e)
            # error_dialog.exec_()
            # raise e
        except Exception as e:
            error_dialog = smart_dialogs.ErrorDialog(e)
            error_dialog.exec_()
            raise e

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner
