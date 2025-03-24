from qtpy.QtCore import Signal
from qtpy.QtWidgets import QTabWidget

from smks_core.src.python.functions import get_tool_tip_from_function
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.qt.blocks.curve_tools_widget import CurveToolsWidget
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.\
    create_from_components_widget import CreateFromComponentsWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    import CreateWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget\
    .generate_from_ffd_widget import GenerateItemsFromFfdWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.\
    rig_selected_widget import RigSelectedWidget
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.\
    update_shape_widget import UpdateShapeWidget


class TabsWidget(QTabWidget):
    # CreateWidget signals
    create_dag_node_clicked = Signal()
    create_multiple_dag_nodes_clicked = Signal()
    snap_items_clicked = Signal()
    set_snap_targets_clicked = Signal()
    show_local_axes_changed = Signal(bool)
    auto_parent_changed = Signal(bool)
    auto_orient_changed = Signal(bool)
    auto_rig_changed = Signal(bool)
    auto_color_changed = Signal(bool)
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

    # CreateFromComponentsWidget
    add_loop_clicked = Signal()
    remove_loop_clicked = Signal()
    reset_loops_clicked = Signal()
    reselect_loop_clicked = Signal()
    add_up_clicked = Signal()
    remove_up_clicked = Signal()
    reset_ups_clicked = Signal()
    reselect_up_clicked = Signal()
    generate_items_from_loops_clicked = Signal()

    # UpdateShapeWidget signals
    update_shape_from_preset_clicked = Signal()
    update_shape_with_locator_clicked = Signal()
    update_shape_from_last_selected_clicked = Signal()
    update_shape_from_vertices_clicked = Signal()
    select_cvs_clicked = Signal()
    export_shape_data_clicked = Signal()
    import_shape_data_clicked = Signal()
    replace_shape_changed = Signal(bool)

    # RigSelectedWidget signals
    rig_selected_transforms_clicked = Signal()
    orient_selected_items_clicked = Signal()
    auto_up_axis_vec_changed = Signal(Vector3)
    create_nulls_clicked = Signal()
    create_cancel_nulls_clicked = Signal()

    # CurveToolsWidget signals
    create_curve_from_rings_clicked = Signal()
    create_joints_from_rings_clicked = Signal()
    create_curve_and_joints_from_rings_clicked = Signal()
    rig_curve_clicked = Signal()

    # GenerateItemsFromFfdWidget signals
    auto_skin_ffd_changed = Signal(bool)
    ffd_right_to_left_axis_changed = Signal(Vector3)
    mirror_ffd_clicked = Signal()
    generate_items_from_ffd_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._tabs = []

        _create_widget = CreateWidget()
        self._connect_signals_from_create_widget(_create_widget)
        self.add_widget(_create_widget, 'create')

        _create_from_components_widget = CreateFromComponentsWidget()
        self._connect_signals_from_create_from_components_widget(
                _create_from_components_widget)
        self.add_widget(_create_from_components_widget, 'loops')

        _update_shape_widget = UpdateShapeWidget()
        self._connect_signals_from_update_shape_widget(_update_shape_widget)
        self.add_widget(_update_shape_widget, 'shapes')

        _rig_selected_widget = RigSelectedWidget()
        self._connect_signals_from_rig_selected_widget(_rig_selected_widget)
        self.add_widget(_rig_selected_widget, 'rig')

        rig_curve_widget = CurveToolsWidget()
        self._connect_signals_from_curve_tools_widget(rig_curve_widget)
        self.add_widget(rig_curve_widget, 'curve')

        generate_items_from_ffd_widget = GenerateItemsFromFfdWidget()
        self._connect_signals_from_generate_items_from_ffd_widget(
                generate_items_from_ffd_widget)
        self.add_widget(generate_items_from_ffd_widget, 'ffd')

    # region Properties
    @property
    def tabs(self):
        return self._tabs

    @property
    def replace_shape(self):
        return self.update_shape_ui.replace_shape

    @property
    def auto_up_axis(self):
        return self.rig_selected_ui.auto_up_axis
    # endregion

    # region Public Methods
    def add_widget(self, widget, icon_name):
        index = len(self._tabs)
        self.addTab(widget, SmartIcon(icon_name), '')
        self._tabs.append(widget)
        self.setTabToolTip(index, get_tool_tip_from_function(widget))

    def get_create_from_components_view(self):
        return self.create_from_components_widget
    # endregion

    # region Private Methods
    def _connect_signals_from_create_widget(self, widget: CreateWidget):
        widget.create_dag_node_clicked.connect(
                self.create_dag_node_clicked.emit)
        widget.create_multiple_dag_nodes_clicked.connect(
                self.create_multiple_dag_nodes_clicked.emit)
        widget.snap_items_clicked.connect(self.snap_items_clicked.emit)
        widget.set_snap_targets_clicked.connect(
                self.set_snap_targets_clicked.emit)
        widget.show_local_axes_changed.connect(
                self.show_local_axes_changed.emit)
        widget.auto_parent_changed.connect(self.auto_parent_changed.emit)
        widget.auto_orient_changed.connect(self.auto_orient_changed.emit)
        widget.auto_rig_changed.connect(self.auto_rig_changed.emit)
        widget.auto_color_changed.connect(self.auto_color_changed.emit)
        widget.show_joint_orient_clicked.connect(
                self.show_joint_orient_clicked.emit)
        widget.hide_joint_orient_clicked.connect(
                self.hide_joint_orient_clicked.emit)
        widget.show_local_rotation_axes_clicked.connect(
                self.show_local_rotation_axes_clicked.emit)
        widget.hide_local_rotation_axes_clicked.connect(
                self.hide_local_rotation_axes_clicked.emit)
        widget.show_rotate_order_clicked.connect(
                self.show_rotate_order_clicked.emit)
        widget.normal_display_clicked.connect(self.normal_display_clicked.emit)
        widget.template_display_clicked.connect(
                self.template_display_clicked.emit)
        widget.reference_display_clicked.connect(
                self.reference_display_clicked.emit)
        widget.set_ref_item_clicked.connect(self.set_ref_item_clicked.emit)
        widget.create_rivet_clicked.connect(self.create_rivet_clicked.emit)
        widget.create_riveted_anim_clicked.connect(
                self.create_riveted_anim_clicked.emit)
        widget.parent_to_rivet_on_plane_clicked.connect(
                self.parent_to_rivet_on_plane_clicked.emit)

    def _connect_signals_from_create_from_components_widget(
            self, widget: CreateFromComponentsWidget):
        widget.add_loop_clicked.connect(self.add_loop_clicked.emit)
        widget.remove_loop_clicked.connect(self.remove_loop_clicked.emit)
        widget.reset_loops_clicked.connect(self.reset_loops_clicked.emit)
        widget.reselect_loop_clicked.connect(self.reselect_loop_clicked.emit)
        widget.add_up_clicked.connect(self.add_up_clicked.emit)
        widget.remove_up_clicked.connect(self.remove_up_clicked.emit)
        widget.reset_ups_clicked.connect(self.reset_ups_clicked.emit)
        widget.reselect_up_clicked.connect(self.reselect_up_clicked.emit)
        widget.generate_items_from_loops_clicked.connect(
                self.generate_items_from_loops_clicked.emit)

    def _connect_signals_from_update_shape_widget(self,
                                                 widget: UpdateShapeWidget):
        widget.update_shape_from_preset_clicked.connect(
                self.update_shape_from_preset_clicked.emit)
        widget.update_shape_with_locator_clicked.connect(
                self.update_shape_with_locator_clicked.emit)
        widget.update_shape_from_last_selected_clicked.connect(
                self.update_shape_from_last_selected_clicked.emit)
        widget.update_shape_from_vertices_clicked.connect(
                self.update_shape_from_vertices_clicked.emit)
        widget.select_cvs_clicked.connect(self.select_cvs_clicked.emit)
        widget.export_shape_data_clicked.connect(
                self.export_shape_data_clicked.emit)
        widget.import_shape_data_clicked.connect(
                self.import_shape_data_clicked.emit)
        widget.replace_shape_changed.connect(self.replace_shape_changed.emit)

    def _connect_signals_from_rig_selected_widget(self,
                                                 widget: RigSelectedWidget):
        widget.rig_selected_transforms_clicked.connect(
                self.rig_selected_transforms_clicked.emit)
        widget.orient_selected_items_clicked.connect(
                self.orient_selected_items_clicked.emit)
        widget.auto_up_axis_vec_changed.connect(
                self.auto_up_axis_vec_changed.emit)
        widget.create_nulls_clicked.connect(self.create_nulls_clicked.emit)
        widget.create_cancel_nulls_clicked.connect(
                self.create_cancel_nulls_clicked.emit)

    def _connect_signals_from_curve_tools_widget(self,
                                                 widget: CurveToolsWidget):
        widget.create_curve_from_rings_clicked.connect(
                self.create_curve_from_rings_clicked.emit)
        widget.create_joints_from_rings_clicked.connect(
                self.create_joints_from_rings_clicked.emit)
        widget.create_curve_and_joints_from_rings_clicked.connect(
                self.create_curve_and_joints_from_rings_clicked.emit)
        widget.rig_curve_clicked.connect(self.rig_curve_clicked.emit)

    def _connect_signals_from_generate_items_from_ffd_widget(
            self, widget: GenerateItemsFromFfdWidget):
        widget.auto_skin_ffd_changed.connect(self.auto_skin_ffd_changed.emit)
        widget.ffd_right_to_left_axis_changed.connect(
                self.ffd_right_to_left_axis_changed.emit)
        widget.mirror_ffd_clicked.connect(self.mirror_ffd_clicked.emit)
        widget.generate_items_from_ffd_clicked.connect(
                self.generate_items_from_ffd_clicked.emit)
    # endregion
