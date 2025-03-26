from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout

from smks_core.src.logging import LOGGER
from smks_core.src.maya.naming_conventions.enums import NamingConventionName
from smks_core.src.maya.nodes.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.rigging.enums import RigModeName
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.observer_pattern import connect_signals_to_signals
from smks_core.src.qt.dialogs.maya_dialog import MayaDialog
from supa.lib.py_tools.base_mvc_pattern.view import BaseMVCView
from supa.lib.py_tools.features.rigging_dialog.view.rigging_widget import (
    RiggingWidget)


class RiggingDialog(MayaDialog):
    """
    Rigging Dialog
    """
    ui_name = 'rigging_dialog'

    # RiggingWidget signals
    transform_type_changed = Signal(MayaXform)
    shape_type_changed = Signal(MayaShapeType)
    shape_preset_changed = Signal(ShapePreset)
    aim_axis_changed = Signal(Vector3)
    up_axis_changed = Signal(Vector3)
    rig_mode_changed = Signal(RigModeName)
    naming_convention_changed = Signal(NamingConventionName)
    set_shapes_color_clicked = Signal()
    set_shapes_scale_clicked = Signal()
    show_local_axes_changed = Signal(bool)
    auto_parent_changed = Signal(bool)
    auto_orient_changed = Signal(bool)
    auto_rig_changed = Signal(bool)
    auto_color_changed = Signal(bool)
    create_dag_node_clicked = Signal()
    create_multiple_dag_nodes_clicked = Signal()
    snap_items_clicked = Signal()
    set_snap_targets_clicked = Signal()
    show_joint_orient_clicked = Signal()
    hide_joint_orient_clicked = Signal()
    show_local_rotation_axes_clicked = Signal()
    hide_local_rotation_axes_clicked = Signal()
    show_rotate_order_clicked = Signal()
    normal_display_clicked = Signal()
    template_display_clicked = Signal()
    reference_display_clicked = Signal()
    set_ref_item_clicked = Signal()
    create_rivet_clicked = Signal()
    create_riveted_anim_clicked = Signal()
    parent_to_rivet_on_plane_clicked = Signal()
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
        main_layout = QVBoxLayout()
        widget = RiggingWidget(parent=self)
        widget.create_nulls_clicked.connect(self._handle_create_nulls_clicked)
        connect_signals_to_signals(widget, self)
        main_layout.addWidget(widget)
        self.setLayout(main_layout)

    def set_create_from_components_controller(self, controller):
        self.widget.set_create_from_components_controller(controller)

    def _handle_create_nulls_clicked(self):
        LOGGER.info('Clicked')
