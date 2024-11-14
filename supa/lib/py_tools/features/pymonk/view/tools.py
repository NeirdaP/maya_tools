from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import (
    ConfirmDialog)


def get_user_confirm(message: str) -> int:
    """
    Display a confirm dialog including the given text message.
    Args:
        message: text message

    Returns:
        user choice
    """
    assert isinstance(message, str), (f'Expected a message of type str, '
                                      f'got: {type(message)}')
    dialog = ConfirmDialog(message)
    return dialog.exec_()
