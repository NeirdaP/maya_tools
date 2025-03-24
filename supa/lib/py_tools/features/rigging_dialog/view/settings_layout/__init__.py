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
    transform_type_changed = Signal(MayaXform)
    shape_type_changed = Signal(MayaShapeType)
    shape_preset_layout = Signal(ShapePreset)
    aim_axis_changed = Signal(Vector3)
    up_axis_changed = Signal(Vector3)
    rig_mode_changed = Signal(RigModeName)
    naming_convention_changed = Signal(NamingConventionName)

    def __init__(self):
        super().__init__()
        self.menus_layout = MenusLayout()
        self.scale_and_mirror_plane_layout = ScaleAndMirrorPlaneLayout()
        self.parent_and_orient_layout = ParentAndOrientLayout()
        self.item_type_layout = ItemTypeLayout()

        layout = self.layout()
        layout.addLayout(self.menus_layout)
        layout.addLayout(self.scale_and_mirror_plane_layout)
        layout.addLayout(self.parent_and_orient_layout)
        layout.addLayout(self.item_type_layout)

    def _connect_signals_from_menus_layout(self, widget: MenusLayout):
        widget.transform_type_changed.connect(self.transform_type_changed.emit)
        widget.shape_type_changed.connect(self.shape_type_changed.emit)
        widget.shape_preset_layout.connect(self.shape_preset_layout.emit)
        widget.aim_axis_changed.connect(self.aim_axis_changed.emit)
        widget.up_axis_changed.connect(self.up_axis_changed.emit)
        widget.rig_mode_changed.connect(self.rig_mode_changed.emit)
        widget.naming_convention_changed.connect(
                self.naming_convention_changed.emit)
