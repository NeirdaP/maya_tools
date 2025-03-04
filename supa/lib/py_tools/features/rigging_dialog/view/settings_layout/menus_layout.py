from qtpy.QtWidgets import QVBoxLayout, QGridLayout

from smks_core.src.maya.nodes.shapes.enums import MayaShapeType

from supa.lib.py_tools.qt.layouts.aim_axis_combo_menu_layout import (
    AimAxisComboMenuLayout)
from supa.lib.py_tools.qt.layouts.naming_convention_combo_menu_layout import (
    NamingConventionComboMenuLayout)
from supa.lib.py_tools.qt.layouts.rig_mode_combo_menu_layout import (
    RigModeComboMenuLayout)
from supa.lib.py_tools.qt.layouts.shape_preset_combo_menu_layout import (
    ShapePresetComboMenuLayout)
from supa.lib.py_tools.qt.layouts.shape_type_combo_menu_layout import (
    ShapeTypeComboMenuLayout)
from supa.lib.py_tools.qt.layouts.transform_type_combo_menu_layout import (
    TransformTypeComboMenuLayout)
from supa.lib.py_tools.qt.layouts.up_axis_combo_menu_layout import (
    UpAxisComboMenuLayout)


class MenusLayout(QVBoxLayout):
    def __init__(self):
        super().__init__()
        self.setContentsMargins(0, 0, 0, 0)
        transform_type_layout = TransformTypeComboMenuLayout()
        self.transform_type_changed = transform_type_layout.value_changed

        shape_type_layout = ShapeTypeComboMenuLayout()
        self.shape_type_changed = shape_type_layout.value_changed
        shape_type_layout.value_changed.connect(self._update_preset_layout)

        shape_preset_layout = ShapePresetComboMenuLayout()
        self.shape_preset_changed = shape_preset_layout.value_changed
        self._shape_preset_layout = shape_preset_layout

        aim_axis_layout = AimAxisComboMenuLayout()
        self.aim_axis_changed = aim_axis_layout.value_changed

        up_axis_layout = UpAxisComboMenuLayout()
        self.up_axis_changed = up_axis_layout.value_changed

        rig_mode_layout = RigModeComboMenuLayout()
        self.rig_mode_changed = rig_mode_layout.value_changed

        naming_convention_layout = NamingConventionComboMenuLayout()
        self.naming_convention_changed = (
            naming_convention_layout.value_changed)

        menu_layout = QGridLayout()
        menu_layout.addLayout(transform_type_layout, 0, 0)
        menu_layout.addLayout(shape_type_layout, 0, 1)
        menu_layout.addLayout(shape_preset_layout, 0, 2)
        menu_layout.addLayout(aim_axis_layout, 0, 3)
        menu_layout.addLayout(up_axis_layout, 0, 4)
        menu_layout.addLayout(rig_mode_layout, 0, 5)
        menu_layout.addLayout(naming_convention_layout, 0, 6)

        self.addLayout(menu_layout)

    def set_naming_convention_index(self, naming_convention_index):
        self.controller.naming_convention_index = naming_convention_index

    def subscribe(self, callback):
        for layout in (self.transform_type_layout, self.shape_type_layout):
            layout.subscribe(callback)

    def initialize_shape_type(self, *args, **kwargs):
        self.shape_type_layout.initialize(*args, **kwargs)

    def initialize_aim_axis(self, *args, **kwargs):
        self.aim_axis_layout.initialize(*args, **kwargs)

    def initialize_up_axis(self, *args, **kwargs):
        self.up_axis_layout.initialize(*args, **kwargs)

    def _update_preset_layout(self, shape_type: MayaShapeType):
        self._shape_preset_layout.set_widgets_enabled(
                shape_type is MayaShapeType.NURBS_CURVE)
