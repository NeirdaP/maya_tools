from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout, QGridLayout

from smks_core.src.maya.naming_conventions.enums import NamingConventionName
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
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


# from smks_core.src.qt.blocks import (
#     AimAxisComboMenuLayout)
#
# from smks_core.src.qt.blocks import NamingConventionComboMenuLayout
# from smks_core.src.qt.blocks import (
#     RigModeComboMenuLayout)
#
# from smks_core.src.qt.blocks import (
#     ShapePresetComboMenuLayout)
# from smks_core.src.qt.blocks import (
#     ShapeTypeComboMenuLayout)
#
# from smks_core.src.qt.blocks import (
#     TransformTypeComboMenuLayout)
# from smks_core.src.qt.blocks import (
#     UpAxisComboMenuLayout)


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
        self._transform_type_layout = TransformTypeComboMenuLayout()
        self._transform_type_layout.value_changed.connect(
                self.transform_type_changed.emit)

        self._shape_type_layout = ShapeTypeComboMenuLayout()
        self._shape_type_layout.value_changed.connect(
                self.shape_type_changed.emit)
        self._shape_type_layout.value_changed.connect(
                self._update_preset_layout)

        self._shape_preset_layout = ShapePresetComboMenuLayout()
        self._shape_preset_layout.value_changed.connect(
                self.shape_preset_changed.emit)

        self._aim_axis_layout = AimAxisComboMenuLayout()
        self._aim_axis_layout.value_changed.connect(self.aim_axis_changed.emit)

        self._up_axis_layout = UpAxisComboMenuLayout()
        self._up_axis_layout.value_changed.connect(self.up_axis_changed.emit)

        self._rig_mode_layout = RigModeComboMenuLayout()
        self._rig_mode_layout.value_changed.connect(self.rig_mode_changed.emit)

        self._naming_convention_layout = NamingConventionComboMenuLayout()
        self._naming_convention_layout.value_changed.connect(
                self.naming_convention_changed.emit)

        menu_layout = QGridLayout()
        menu_layout.addLayout(self._transform_type_layout, 0, 0)
        menu_layout.addLayout(self._shape_type_layout, 0, 1)
        menu_layout.addLayout(self._shape_preset_layout, 0, 2)
        menu_layout.addLayout(self._aim_axis_layout, 0, 3)
        menu_layout.addLayout(self._up_axis_layout, 0, 4)
        menu_layout.addLayout(self._rig_mode_layout, 0, 5)
        menu_layout.addLayout(self._naming_convention_layout, 0, 6)

        self.addLayout(menu_layout)

    def set_transform_type_index(self, transform_type_index):
        self._transform_type_layout.set_index(transform_type_index)

    def set_shape_type_index(self, shape_type_index):
        self._shape_type_layout.set_index(shape_type_index)

    def set_shape_preset_index(self, shape_preset_index):
        self._shape_preset_layout.set_index(shape_preset_index)

    def set_aim_axis_index(self, aim_axis_index):
        self._aim_axis_layout.set_index(aim_axis_index)

    def set_up_axis_index(self, up_axis_index):
        self._up_axis_layout.set_index(up_axis_index)

    def set_rig_mode_index(self, rig_mode_index):
        self._rig_mode_layout.set_index(rig_mode_index)

    def set_naming_convention_index(self, naming_convention_index):
        self._naming_convention_layout.set_index(naming_convention_index)

    def initialize_shape_type(self, *args, **kwargs):
        self.shape_type_layout.initialize(*args, **kwargs)

    def initialize_aim_axis(self, *args, **kwargs):
        self.aim_axis_layout.initialize(*args, **kwargs)

    def initialize_up_axis(self, *args, **kwargs):
        self.up_axis_layout.initialize(*args, **kwargs)

    def _update_preset_layout(self, shape_type: MayaShapeType):
        self._shape_preset_layout.set_widgets_enabled(
                shape_type is MayaShapeType.NURBS_CURVE)
