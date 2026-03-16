from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QHBoxLayout

from smks_core.src.smks_utils.maths import Vector3

from smks_core.src.maya.naming_conventions.enums import NamingConventionName
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets import (
    ShapePreset)
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.core.enums import RigModeName
from smks_core.src.qt.observer_pattern import (
    connect_children_signals_to_parent)

# Local Imports
from maya_tools.src.lib.py_tools.features.rigging_dialog.view.settings_widget\
    .menus_layout import MenusLayout
from maya_tools.src.lib.py_tools.features.rigging_dialog.view.settings_widget\
    .item_type_layout import ItemTypeLayout
from .scale_and_mirror_plane_widget import ScaleAndMirrorPlaneWidget
from .parent_and_orient_widget import ParentAndOrientWidget


class SettingsWidget(QWidget):
    """Unused?"""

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
    auto_show_local_axes_changed = Signal(bool)
    auto_parent_changed = Signal(bool)
    auto_orient_changed = Signal(bool)
    auto_rig_changed = Signal(bool)
    auto_color_changed = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        main_layout = QHBoxLayout()

        menus_layout = MenusLayout()
        scale_and_mirror_plane_widget = ScaleAndMirrorPlaneWidget()
        parent_and_orient_layout = ParentAndOrientWidget()
        item_type_layout = ItemTypeLayout()

        connect_children_signals_to_parent([
            menus_layout, scale_and_mirror_plane_widget,
            parent_and_orient_layout, item_type_layout], self)

        # layout = self.layout()  # Deprecated?

        main_layout.addLayout(menus_layout)
        main_layout.addWidget(scale_and_mirror_plane_widget)
        main_layout.addLayout(parent_and_orient_layout)
        main_layout.addLayout(item_type_layout)

        self.setLayout(main_layout)
