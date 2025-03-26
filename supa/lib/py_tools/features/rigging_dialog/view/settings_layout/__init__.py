from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout

from smks_core.src.maya.naming_conventions.enums import NamingConventionName
from smks_core.src.maya.nodes.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.rigging.enums import RigModeName
from smks_core.src.python.maths.vectors.data_formats import Vector3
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
        _menus_layout = MenusLayout()
        self._connect_signals_from_menus_layout(_menus_layout)

        _scale_and_mirror_plane_layout = ScaleAndMirrorPlaneLayout()
        self._connect_signals_from_scale_and_mirror_plane_layout(
                _scale_and_mirror_plane_layout)

        _parent_and_orient_layout = ParentAndOrientLayout()
        self._connect_signals_from_parent_and_orient_layout(
                _parent_and_orient_layout)

        _item_type_layout = ItemTypeLayout()

        layout = self.layout()
        layout.addLayout(_menus_layout)
        layout.addLayout(_scale_and_mirror_plane_layout)
        layout.addLayout(_parent_and_orient_layout)
        layout.addLayout(_item_type_layout)

    def _connect_signals_from_menus_layout(self, widget: MenusLayout):
        widget.transform_type_changed.connect(self.transform_type_changed.emit)
        widget.shape_type_changed.connect(self.shape_type_changed.emit)
        widget.shape_preset_changed.connect(self.shape_preset_changed.emit)
        widget.aim_axis_changed.connect(self.aim_axis_changed.emit)
        widget.up_axis_changed.connect(self.up_axis_changed.emit)
        widget.rig_mode_changed.connect(self.rig_mode_changed.emit)
        widget.naming_convention_changed.connect(
                self.naming_convention_changed.emit)

    def _connect_signals_from_scale_and_mirror_plane_layout(
            self, widget: ScaleAndMirrorPlaneLayout):
        widget.set_shapes_color_clicked.connect(
                self.set_shapes_color_clicked.emit)
        widget.set_shapes_scale_clicked.connect(
                self.set_shapes_scale_clicked.emit)

    def _connect_signals_from_parent_and_orient_layout(
            self, widget: ParentAndOrientLayout):
        widget.show_local_axes_changed.connect(
                self.show_local_axes_changed.emit)
        widget.auto_parent_changed.connect(self.auto_parent_changed.emit)
        widget.auto_orient_changed.connect(self.auto_orient_changed.emit)
        widget.auto_rig_changed.connect(self.auto_rig_changed.emit)
        widget.auto_color_changed.connect(self.auto_color_changed.emit)
