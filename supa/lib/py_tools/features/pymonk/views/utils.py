from typing import Optional, Type, Dict, Any

from PySide2.QtCore import QObject
from qtpy.QtWidgets import QWidget

from smks_core.src.maya.nodes.attributes.custom_attribute import \
    CustomAttribute
from smks_core.src.pymonk.core.maya.limb_attributes import LimbAttribute
from supa.lib.py_tools.features.pymonk.views.dialogs.confirm_dialog import \
    ConfirmDialog
from supa.lib.py_tools.features.pymonk.views.widgets.limb_type_combo_box import \
    LimbTypeComboBox
from supa.lib.py_tools.maya_qt.constants import MAYA_ATTR_TYPE_TO_WIDGET
from smks_core.src.qt.widgets.combo_boxes.sides_combo_box import (
    SidesComboBox)


def get_widget_type(attribute) -> Optional[Type[QWidget]]:
    if attribute == LimbAttribute.SIDE:
        return SidesComboBox
    elif attribute == LimbAttribute.BUILD_TYPE:
        return LimbTypeComboBox
    widget = MAYA_ATTR_TYPE_TO_WIDGET.get(attribute.attribute_type)
    return widget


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
