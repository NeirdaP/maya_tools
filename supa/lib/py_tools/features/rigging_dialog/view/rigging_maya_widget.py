from pymel.core.nodetypes import Transform
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout, QLabel

from smks_core.src.colors.data_formats import Color
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.naming_conventions.enums import NamingConventionName
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.rigging.enums import RigModeName
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.observer_pattern import (
    connect_children_signals_to_parent)
from smks_core.src.qt.dialogs.color_dialog import ColorDialog
from smks_core.src.qt.dialogs.maya_dialog import MayaWidget
from smks_core.src.qt.dialogs.resize_dialog import ResizeDialog
from smks_core.src.qt.signals import ItemChange
from supa.lib.py_tools.features.rigging_dialog.view.rigging_widget import (
    RiggingWidget)


class RiggingMayaWidget(MayaWidget):
    """
    Rigging Dialog
    """
    ui_name = 'rigging_dialog'

    shapes_scale_changed = Signal(Vector3)

    # ColorDialog
    color_clicked = Signal(Color)
    outliner_color_state_changed = Signal(bool)

    # RiggingWidget signals
    transform_type_changed = Signal(MayaXform)
    shape_type_changed = Signal(MayaShapeType)
    shape_preset_changed = Signal(ShapePreset)
    aim_axis_changed = Signal(Vector3)
    up_axis_changed = Signal(Vector3)
    rig_mode_changed = Signal(RigModeName)
    naming_convention_changed = Signal(NamingConventionName)
    manual_scale_changed = Signal(float)
    auto_scale_changed = Signal(bool)
    mirror_plane_index_changed = Signal(int)
    set_shapes_color_clicked = Signal()
    set_shapes_scale_clicked = Signal()
    auto_show_local_axes_changed = Signal(bool)
    auto_parent_changed = Signal(bool)
    auto_orient_changed = Signal(bool)
    auto_rig_changed = Signal(bool)
    auto_color_changed = Signal(bool)
    create_dag_node_clicked = Signal()
    create_multiple_dag_nodes_clicked = Signal()
    snap_targets_changed = Signal()
    snap_items_clicked = Signal()
    show_joint_orient_clicked = Signal()
    hide_joint_orient_clicked = Signal()
    show_local_rotation_axes_clicked = Signal()
    hide_local_rotation_axes_clicked = Signal()
    show_rotate_order_clicked = Signal()
    normal_display_clicked = Signal()
    template_display_clicked = Signal()
    reference_display_clicked = Signal()
    ref_item_changed = Signal(ItemChange)
    cancel_null_state_changed = Signal(bool)
    create_rivet_clicked = Signal()
    create_riveted_anim_clicked = Signal()
    link_to_rivet_on_plane_clicked = Signal()
    add_loop_clicked = Signal()
    remove_loop_clicked = Signal()
    reset_loops_clicked = Signal()
    reselect_loop_clicked = Signal()
    add_up_clicked = Signal()
    remove_up_clicked = Signal()
    reset_ups_clicked = Signal()
    reselect_up_clicked = Signal()
    generate_items_from_loops_clicked = Signal()
    update_shape_from_preset_clicked = Signal()
    update_shape_with_locator_clicked = Signal()
    update_shape_from_last_selected_clicked = Signal()
    update_shape_from_vertices_clicked = Signal()
    select_cvs_clicked = Signal()
    export_shape_data_clicked = Signal()
    import_shape_data_clicked = Signal()
    replace_shape_changed = Signal(bool)
    controller_changed = Signal(Transform)
    rig_selected_transforms_clicked = Signal()
    orient_selected_items_clicked = Signal()
    auto_up_axis_vec_changed = Signal(Vector3)
    create_nulls_clicked = Signal()
    create_cancel_nulls_clicked = Signal()
    add_squash_clicked = Signal()
    create_curve_from_rings_clicked = Signal()
    create_joints_from_rings_clicked = Signal()
    create_curve_and_joints_from_rings_clicked = Signal()
    create_chain_from_curve_clicked = Signal()
    create_curve_from_chain_clicked = Signal()
    joints_amount_changed = Signal(int)
    rig_curve_clicked = Signal()
    auto_skin_ffd_changed = Signal(bool)
    ffd_right_to_left_axis_changed = Signal(Vector3)
    mirror_ffd_clicked = Signal()
    generate_items_from_ffd_clicked = Signal()

    def __init__(self):
        super().__init__()
        # External Dialogs
        self._shapes_scale_dialog = ResizeDialog(parent=self)
        self._shapes_color_dialog = ColorDialog(parent=self)

        # Internal Layouts and Widgets
        main_layout = QVBoxLayout()
        self._widget = RiggingWidget(parent=self)
        self._widget.set_shapes_color_clicked.connect(
                self._handle_shapes_color_clicked)
        self._widget.set_shapes_scale_clicked.connect(
                self._handle_shapes_scale_clicked)
        connect_children_signals_to_parent([
            self._widget, self._shapes_color_dialog], self)
        main_layout.addWidget(self._widget)
        main_layout.addWidget(QLabel('Lol'))
        self.setLayout(main_layout)

    # region Public Method
    def set_transform_type_index(self, transform_type_index: int):
        self._widget.set_transform_type_index(transform_type_index)

    def set_shape_type_index(self, shape_type_index: int):
        self._widget.set_shape_type_index(shape_type_index)

    def set_shape_preset_index(self, shape_preset_index: int):
        self._widget.set_shape_preset_index(shape_preset_index)

    def set_aim_axis_index(self, aim_axis_index: int):
        self._widget.set_aim_axis_index(aim_axis_index)

    def set_up_axis_index(self, up_axis: int):
        self._widget.set_up_axis_index(up_axis)

    def set_rig_mode_index(self, rig_mode: int):
        self._widget.set_rig_mode_index(rig_mode)

    def set_naming_convention_index(self, naming_convention_index):
        self._widget.set_naming_convention_index(naming_convention_index)

    def set_mirror_plane_index(self, index: int):
        self._widget.set_mirror_plane_index(index)

    def set_auto_show_local_axes(self, state: bool):
        self._widget.set_auto_show_local_axes(state)

    def set_auto_parent(self, state: bool):
        self._widget.set_auto_parent(state)

    def set_auto_orient(self, state: bool):
        self._widget.set_auto_orient(state)

    def set_auto_rig(self, state: bool):
        self._widget.set_auto_rig(state)

    def set_auto_color(self, state: bool):
        self._widget.set_auto_color(state)

    def set_loop_length(self, length: int):
        self._widget.set_loop_length(length)

    def set_up_length(self, length: int):
        self._widget.set_up_length(length)

    def set_loop_select_index(self, index):
        self._widget.set_loop_select_index(index)

    def set_up_select_index(self, index):
        self._widget.set_up_select_index(index)
    # endregion

    # region Private Methods
    def _handle_shapes_color_clicked(self):
        LOGGER.info('Handling shapes_color_clicked...')
        LOGGER.info(f'self._shapes_color_dialog: {self._shapes_color_dialog}')
        self._shapes_color_dialog.exec_()

    def _handle_shapes_scale_clicked(self):
        """Show the shapes scale dialog"""
        self._shapes_scale_dialog.show()
    # endregion
