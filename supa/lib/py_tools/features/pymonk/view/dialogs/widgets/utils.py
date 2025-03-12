import functools
from typing import Optional, Type

from qtpy.QtWidgets import QWidget, QLabel, QGridLayout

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
    return MAYA_ATTR_TYPE_TO_WIDGET.get(attribute.attribute_type)


def set_last_column_stretch(layout: QGridLayout, last_column_index: int):
    for col in range(last_column_index + 1):
        stretch = col == last_column_index
        LOGGER.info(f'Setting col: {col} stretch to: {stretch}')
        layout.setColumnStretch(col, stretch)


def no_column_stretch(func):
    """Decorator"""
    @functools.wraps(func)  # Preserves function metadata
    def wrapper(self, attributes):
        layout = func(self, attributes)  # Call the original method

        col = 0
        for col in range(len(attributes)):
            layout.setColumnStretch(col, 0)

        # add a stretchable empty column
        extra_col = col + 1
        layout.addWidget(QLabel(''), 0, extra_col)
        layout.setColumnStretch(extra_col, 1)

        return layout
    return wrapper
