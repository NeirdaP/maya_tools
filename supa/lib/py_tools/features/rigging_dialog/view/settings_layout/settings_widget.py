from PySide2.QtWidgets import QHBoxLayout
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget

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
    set_shapes_color_clicked = Signal()
    set_shapes_scale_clicked = Signal()

    # ParentAndOrientLayout
    show_local_axes_changed = Signal(bool)
    auto_parent_changed = Signal(bool)
    auto_orient_changed = Signal(bool)
    auto_rig_changed = Signal(bool)
    auto_color_changed = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        main_layout = QHBoxLayout()

        settings = [MenusLayout(), ScaleAndMirrorPlaneLayout(),
                    ParentAndOrientLayout(), ItemTypeLayout()]
        for layout in settings:
            main_layout.addLayout(layout)
            connect_child_signals_to_parent_signals(layout, self)

        # layout = self.layout()  # Deprecated?

        self.setLayout(main_layout)
