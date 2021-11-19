from smks_core.utils.python import logging_tools
import traceback
from . import smart_dialogs

LOGGER = logging_tools.get_smks_core_logger()


def notify_user(func):
    """Decorator that allows user notification for any raise exception."""

    def inner(*args, **kwargs):
        LOGGER.debug(
            "Applying 'notify_user' decorator to func: {}...".format(
                func.__name__))
        try:
            func(*args, **kwargs)
        except Exception as e:
            LOGGER.debug('An Exception occured!')
            print '-' * 80
            traceback.print_exc()
            print '-' * 80
            error_dialog = smart_dialogs.ErrorDialog(e.message)
            error_dialog.exec_()
            # raise

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner
