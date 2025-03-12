from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from supa.lib.py_tools.qt.widgets.combo_boxes.axis_2d_combo_box import (
    Axis2DComboBox)
from supa.lib.py_tools.qt.widgets.combo_boxes.axis_combo_box import (
    AxisComboBox)
from supa.lib.py_tools.qt.widgets.combo_boxes.sides_combo_box import (
    SidesComboBox)
from supa.lib.py_tools.qt.widgets.smart_spin_box import SmartSpinBox

MAYA_ATTR_TYPE_TO_WIDGET = {
    # MayaAttributeType.BOOL  : CheckButton,
    # MayaAttributeType.BOOL  : QcheckBox,
    MayaAttributeType.SHORT : SmartSpinBox,
    MayaAttributeType.SHORT2: Axis2DComboBox,
    MayaAttributeType.SHORT3: AxisComboBox,
    MayaAttributeType.STRING: SidesComboBox
}
