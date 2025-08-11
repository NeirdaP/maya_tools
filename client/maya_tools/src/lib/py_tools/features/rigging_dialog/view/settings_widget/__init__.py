from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout

# Core - Maya
from smks_core.src.maya.naming_conventions.enums import NamingConventionName

# Core - Maya - Nodes
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.nodes.xforms.enums import MayaXform

# Core - Maya - Rigging
from smks_core.src.maya.rigging.enums import RigModeName

# Core - Python
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.observer_pattern import (
    connect_children_signals_to_parent)

# Maya Tools
from maya_tools.src.lib.py_tools.features.rigging_dialog.view.settings_widget\
    .menus_layout import MenusLayout
from maya_tools.src.lib.py_tools.features.rigging_dialog.view.settings_widget\
    .item_type_layout import ItemTypeLayout

# Maya Tools - Rigging Dialog
from .scale_and_mirror_plane_widget import ScaleAndMirrorPlaneWidget
from .parent_and_orient_widget import ParentAndOrientWidget


class SettingsWidget(QWidget):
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
    mirror_plane_index_changed = Signal(int)
    set_shapes_color_clicked = Signal()
    set_shapes_scale_clicked = Signal()

    # ParentAndOrientLayout
    auto_show_local_axes_changed = Signal(bool)
    auto_parent_changed = Signal(bool)
    auto_orient_changed = Signal(bool)
    auto_rig_changed = Signal(bool)
    auto_color_changed = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        self._menus_layout = MenusLayout()
        self._scale_and_mirror_plane_widget = ScaleAndMirrorPlaneWidget(
                parent=self)
        self._parent_and_orient_widget = ParentAndOrientWidget()

        connect_children_signals_to_parent([
            self._menus_layout,
            self._scale_and_mirror_plane_widget,
            self._parent_and_orient_widget], self)

        _item_type_layout = ItemTypeLayout()

        main_layout.addLayout(self._menus_layout)
        main_layout.addWidget(self._scale_and_mirror_plane_widget)
        main_layout.addWidget(self._parent_and_orient_widget)
        main_layout.addLayout(_item_type_layout)

        self.setLayout(main_layout)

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

    def set_mirror_plane_index(self, index: int):
        self._scale_and_mirror_plane_widget.set_mirror_plane_index(index)

    def set_auto_show_local_axes(self, state: bool):
        self._parent_and_orient_widget.set_auto_show_local_axes(state)

    def set_auto_parent(self, state: bool):
        self._parent_and_orient_widget.set_auto_parent(state)

    def set_auto_orient(self, state: bool):
        self._parent_and_orient_widget.set_auto_orient(state)

    def set_auto_rig(self, state: bool):
        self._parent_and_orient_widget.set_auto_rig(state)

    def set_auto_color(self, state: bool):
        self._parent_and_orient_widget.set_auto_color(state)
