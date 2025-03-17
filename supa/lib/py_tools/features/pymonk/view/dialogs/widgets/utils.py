from typing import Optional, Type

from qtpy.QtWidgets import QWidget

from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.maya.limb_attributes import LimbAttribute
from supa.lib.py_tools.features.pymonk.view.dialogs.widgets.limb_type_combo_box import \
    LimbTypeComboBox
from supa.lib.py_tools.maya_qt.constants import MAYA_ATTR_TYPE_TO_WIDGET
from supa.lib.py_tools.qt.widgets.combo_boxes.sides_combo_box import (
    SidesComboBox)


def get_widget_type(attribute) -> Optional[Type[QWidget]]:
    if attribute == LimbAttribute.SIDE:
        return SidesComboBox
    elif attribute == LimbAttribute.BUILD_TYPE:
        return LimbTypeComboBox
    widget = MAYA_ATTR_TYPE_TO_WIDGET.get(attribute.attribute_type)
    return widget
