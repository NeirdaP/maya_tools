"""
Convenient module that provides functions to get user inputs through dialogs.
"""

from typing import Optional, Type, Dict, Any

from qtpy.QtCore import QObject
from qtpy.QtWidgets import QWidget

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.maya_qt.constants import MAYA_ATTR_TYPE_TO_WIDGET
from smks_core.src.pymonk.core.maya.limb_attributes import LimbAttribute

from supa.lib.py_tools.features.pymonk.views.dialogs.mirror_limbs_dialog\
    import MirrorLimbsDialog
from supa.lib.py_tools.features.pymonk.views.widgets.limb_type_combo_box\
    import LimbTypeComboBox

from smks_core.src.qt.widgets.combo_boxes.sides_combo_box import SidesComboBox


def get_widget_type(attribute) -> Optional[Type[QWidget]]:
    if attribute == LimbAttribute.SIDE:
        return SidesComboBox
    elif attribute == LimbAttribute.BUILD_TYPE:
        return LimbTypeComboBox
    widget = MAYA_ATTR_TYPE_TO_WIDGET.get(attribute.attribute_type)
    return widget


def reset_widgets(widgets: Dict[CustomAttribute, QWidget]):
    for limb_attribute, widget in widgets.items():
        widget.setEnabled(False)
        widget.set_marked(False)
        try:
            widget.setChecked(False)
        except AttributeError:
            pass

def get_user_custom_shapes():
    """
    TODO - Remove? (UNUSED)
    Ask user to choose if custom shapes should be mirrored
    Returns:

    """
    dialog = MirrorLimbsDialog('Would you like to mirror custom shapes or '
                               'keep circle with radius attribute '
                               'instead?')
    result = dialog.exec_()
    LOGGER.info(f'result: {result}')
    if result:
        return result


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
