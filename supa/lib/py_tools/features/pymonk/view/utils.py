from typing import Dict

from qtpy.QtWidgets import QWidget

from smks_core.src.pymonk.maya.limb_attributes import LimbAttribute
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


def reset_widgets(widgets: Dict[LimbAttribute, QWidget]):
    for limb_attribute, widget in widgets.items():
        widget.setEnabled(False)
        widget.set_marked(False)
        try:
            widget.setChecked(False)
        except AttributeError:
            pass