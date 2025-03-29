from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout

from smks_core.src.maya.naming_conventions.enums import NamingConventionName
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dag.shapes.presets.enums import ShapePreset
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.rigging.enums import RigModeName
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.observer_pattern import connect_child_signals_to_parent_signals
from supa.lib.py_tools.features.rigging_dialog.view.settings_layout\
    .menus_layout import MenusLayout
from supa.lib.py_tools.features.rigging_dialog.view.settings_layout\
    .item_type_layout import ItemTypeLayout
from .scale_and_mirror_plane_layout import ScaleAndMirrorPlaneLayout
from .parent_and_orient_layout import ParentAndOrientLayout


class SettingsLayout(QVBoxLayout):
    # MenusLayout
    transform_type_changed = Signal(MayaXform)
    shape_type_changed = Signal(MayaShapeType)
    shape_preset_changed = Signal(ShapePreset)
    aim_axis_changed = Signal(Vector3)
    up_axis_changed = Signal(Vector3)
    rig_mode_changed = Signal(RigModeName)
    naming_convention_changed = Signal(NamingConventionName)

    # ScaleAndMirrorPlaneLayout
    manual_scale_changed = Signal(float)
    auto_scale_changed = Signal(bool)
    set_shapes_color_clicked = Signal()
    set_shapes_scale_clicked = Signal()

    # ParentAndOrientLayout
    show_local_axes_changed = Signal(bool)
    auto_parent_changed = Signal(bool)
    auto_orient_changed = Signal(bool)
    auto_rig_changed = Signal(bool)
    auto_color_changed = Signal(bool)

    def __init__(self):
        super().__init__()
        self._menus_layout = MenusLayout()
        connect_child_signals_to_parent_signals(self._menus_layout, self)

        self._scale_and_mirror_plane_layout = ScaleAndMirrorPlaneLayout()
        connect_child_signals_to_parent_signals(self._scale_and_mirror_plane_layout, self)

        self._parent_and_orient_layout = ParentAndOrientLayout()
        connect_child_signals_to_parent_signals(self._parent_and_orient_layout, self)

        _item_type_layout = ItemTypeLayout()

        layout = self.layout()
        layout.addLayout(self._menus_layout)
        layout.addLayout(self._scale_and_mirror_plane_layout)
        layout.addLayout(self._parent_and_orient_layout)
        layout.addLayout(_item_type_layout)

    def set_create_from_components_controller(self, controller):
        self._menus_layout.set_create_from_components_controller(controller)

    def set_transform_type_index(self, transform_type):
        self._menus_layout.set_transform_type_index(transform_type)

    def set_shape_type_index(self, shape_type):
        self._menus_layout.set_shape_type_index(shape_type)

    def set_shape_preset_index(self, shape_preset):
        self._menus_layout.set_shape_preset_index(shape_preset)

    def set_aim_axis_index(self, aim_axis):
        self._menus_layout.set_aim_axis_index(aim_axis)

    def set_up_axis_index(self, up_axis):
        self._menus_layout.set_up_axis_index(up_axis)

    def set_rig_mode_index(self, rig_mode):
        self._menus_layout.set_rig_mode_index(rig_mode)

    def set_naming_convention_index(self, naming_convention_index):
        self._menus_layout.set_naming_convention_index(
                naming_convention_index)
