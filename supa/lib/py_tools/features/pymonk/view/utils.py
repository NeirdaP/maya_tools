from typing import Dict, Any

from qtpy.QtCore import QObject
from qtpy.QtWidgets import QWidget

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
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


def reset_widgets(widgets: Dict[CustomAttribute, QWidget]):
    for limb_attribute, widget in widgets.items():
        widget.setEnabled(False)
        widget.set_marked(False)
        try:
            widget.setChecked(False)
        except AttributeError:
            pass


class LimbAttributeChange(QObject):
    """
    Encapsulation QObject that allows using a single signal for any type of
    passed value, without breaking QSignal type safe behavior.
    Emitted by LimbSettingsWidget with its limbs_attribute_changed QSignal
    for MayaLimb Attribute change event.
    """
    def __init__(self, attribute: CustomAttribute, value: Any):
        super().__init__()
        self.attribute = attribute
        self.value = value  # Any type
