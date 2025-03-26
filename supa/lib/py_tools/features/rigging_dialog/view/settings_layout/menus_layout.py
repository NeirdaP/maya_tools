from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout, QGridLayout

from smks_core.src.maya.naming_conventions.enums import NamingConventionName
from smks_core.src.maya.nodes.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.rigging.enums import RigModeName
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.qt.blocks.layouts.aim_axis_combo_menu_layout import (
    AimAxisComboMenuLayout)

from smks_core.src.qt.blocks.layouts.naming_convention_combo_menu_layout\
    import NamingConventionComboMenuLayout
from smks_core.src.qt.blocks.layouts.rig_mode_combo_menu_layout import (
    RigModeComboMenuLayout)

from smks_core.src.qt.blocks.layouts.shape_preset_combo_menu_layout import (
    ShapePresetComboMenuLayout)
from smks_core.src.qt.blocks.layouts.shape_type_combo_menu_layout import (
    ShapeTypeComboMenuLayout)

from smks_core.src.qt.blocks.layouts.transform_type_combo_menu_layout import (
    TransformTypeComboMenuLayout)
from smks_core.src.qt.blocks.layouts.up_axis_combo_menu_layout import (
    UpAxisComboMenuLayout)


class MenusLayout(QVBoxLayout):
    transform_type_changed = Signal(MayaXform)
    shape_type_changed = Signal(MayaShapeType)
    shape_preset_changed = Signal(ShapePreset)
    aim_axis_changed = Signal(Vector3)
    up_axis_changed = Signal(Vector3)
    rig_mode_changed = Signal(RigModeName)
    naming_convention_changed = Signal(NamingConventionName)

    def __init__(self):
        super().__init__()
        self.setContentsMargins(0, 0, 0, 0)
        transform_type_layout = TransformTypeComboMenuLayout()
        transform_type_layout.value_changed.connect(
                self.transform_type_changed.emit)

        shape_type_layout = ShapeTypeComboMenuLayout()
        shape_type_layout.value_changed.connect(self.shape_type_changed.emit)
        shape_type_layout.value_changed.connect(self._update_preset_layout)

        shape_preset_layout = ShapePresetComboMenuLayout()
        shape_preset_layout.value_changed.connect(
                self.shape_preset_changed.emit)

        self._shape_preset_layout = shape_preset_layout

        aim_axis_layout = AimAxisComboMenuLayout()
        aim_axis_layout.value_changed.connect(self.aim_axis_changed.emit)

        up_axis_layout = UpAxisComboMenuLayout()
        up_axis_layout.value_changed.connect(self.up_axis_changed.emit)

        rig_mode_layout = RigModeComboMenuLayout()
        rig_mode_layout.value_changed.connect(self.rig_mode_changed.emit)

        naming_convention_layout = NamingConventionComboMenuLayout()
        naming_convention_layout.value_changed.connect(
                self.naming_convention_changed.emit)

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
