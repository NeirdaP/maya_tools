from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout

from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.qt.blocks.curve_tools_widget import CurveToolsWidget
from supa.lib.py_tools.base_mvc_pattern.view import BaseMVCView, BaseMVCWidget
from supa.lib.py_tools.features.rigging_dialog.view.settings_layout import (
    SettingsLayout, MenusLayout, ScaleAndMirrorPlaneLayout,
    ParentAndOrientLayout)
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget import (
    TabsWidget, CreateFromComponentsWidget, UpdateShapeWidget,
    GenerateItemsFromFfdWidget)
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    import (ButtonsLayout, SnapItemsWidget, DisplayWidget, CreateWidget,
            RivetsWidget)
from smks_core.src.qt.blocks.generate_from_curve_widget import (
    GenerateFromCurveWidget)

from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class RiggingDialog(BaseMVCView):
    """
    Rigging Dialog
    """
    ui_name = 'rigging_dialog'

    # TabsWidget signals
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
    create_curve_from_rings_clicked = Signal()
    create_joints_from_rings_clicked = Signal()
    create_curve_and_joints_from_rings_clicked = Signal()
    rig_curve_clicked = Signal()
    auto_skin_ffd_changed = Signal(bool)
    ffd_right_to_left_axis_changed = Signal(Vector3)
    mirror_ffd_clicked = Signal()
    generate_items_from_ffd_clicked = Signal()

    def __init__(self):
        super().__init__()
        self.setLayout(QVBoxLayout())
        widget = RiggingWidget()
        self.layout().addWidget(widget)

        self._extract_signals_from_rigging_widget(widget)

    def set_create_from_components_controller(self, controller):
        self.widget.set_create_from_components_controller(controller)

    def get_create_from_components_view(self):
        return self.widget.get_create_from_components_view()

    def _extract_signals_from_rigging_widget(self, widget: 'RiggingWidget'):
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
        widget.rig_selected_transforms_clicked.connect(
                self.rig_selected_transforms_clicked.emit)
        widget.orient_selected_items_clicked.connect(
                self.orient_selected_items_clicked.emit)
        widget.auto_up_axis_vec_changed.connect(
                self.auto_up_axis_vec_changed.emit)
        widget.create_nulls_clicked.connect(self.create_nulls_clicked.emit)
        widget.create_cancel_nulls_clicked.connect(
                self.create_cancel_nulls_clicked.emit)
        widget.create_curve_from_rings_clicked.connect(
                self.create_curve_from_rings_clicked.emit)
        widget.create_joints_from_rings_clicked.connect(
                self.create_joints_from_rings_clicked.emit)
        widget.create_curve_and_joints_from_rings_clicked.connect(
                self.create_curve_and_joints_from_rings_clicked.emit)
        widget.rig_curve_clicked.connect(self.rig_curve_clicked.emit)
        widget.auto_skin_ffd_changed.connect(self.auto_skin_ffd_changed.emit)
        widget.ffd_right_to_left_axis_changed.connect(
                self.ffd_right_to_left_axis_changed.emit)
        widget.mirror_ffd_clicked.connect(self.mirror_ffd_clicked.emit)
        widget.generate_items_from_ffd_clicked.connect(
                self.generate_items_from_ffd_clicked.emit)


class RiggingWidget(BaseMVCWidget):
    # TabsWidget signals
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
    create_curve_from_rings_clicked = Signal()
    create_joints_from_rings_clicked = Signal()
    create_curve_and_joints_from_rings_clicked = Signal()
    rig_curve_clicked = Signal()
    auto_skin_ffd_changed = Signal(bool)
    ffd_right_to_left_axis_changed = Signal(Vector3)
    mirror_ffd_clicked = Signal()
    generate_items_from_ffd_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        icon = SmartIcon('gears', parent=self)
        self.setWindowIcon(icon)
        self.setLayout(QVBoxLayout())

        settings_layout: SettingsLayout = SettingsLayout()
        # self._connect_signals_from_settings_layout(settings_layout)

        tab_widget: TabsWidget = TabsWidget(self)
        self._connect_signals_from_tab_widget(tab_widget)

        self.layout().addLayout(settings_layout)
        self.layout().addWidget(tab_widget)
        self.layout().addStretch()

    #  __                  __        __        __
    # /  `  /\  |    |    |__)  /\  /  ` |__/ /__`
    # \__, /~~\ |___ |___ |__) /~~\ \__, |  \ .__/
    def initialize_shape_type(self, *args, **kwargs):
        self.combo_menu_layout.initialize_shape_type(*args, **kwargs)

    def initialize_main_axis(self, *args, **kwargs):
        self.combo_menu_layout.initialize_main_axis(*args, **kwargs)

    def initialize_up_axis(self, *args, **kwargs):
        self.combo_menu_layout.initialize_main_axis(*args, **kwargs)

    def add_ref_pos_item(self):
        """
        Ref Position Item.

        Load a 'reference position item' if you want to make the rivet find
        the closest possible position from it during creation.
        """
        selected_items = self.selected_items
        self.set_ref_item(selected_items[0] if selected_items else None)
        self.view._update_ref_item_position_line()

    def _connect_signals_from_settings_layout(self, widget: SettingsLayout):
        raise NotImplementedError('Please implement')

    def _connect_signals_from_tab_widget(self, widget: TabsWidget):
        # CreateFromComponentsWidget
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

        # UpdateShapeWidget signals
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

        # RigSelectedWidget signals
        widget.rig_selected_transforms_clicked.connect(
                self.rig_selected_transforms_clicked.emit)
        widget.orient_selected_items_clicked.connect(
                self.orient_selected_items_clicked.emit)
        widget.auto_up_axis_vec_changed.connect(
                self.auto_up_axis_vec_changed.emit)
        widget.create_nulls_clicked.connect(self.create_nulls_clicked.emit)
        widget.create_cancel_nulls_clicked.connect(
                self.create_cancel_nulls_clicked.emit)

        # CurveToolsWidget signals
        widget.create_curve_from_rings_clicked.connect(
                self.create_curve_from_rings_clicked.emit)
        widget.create_joints_from_rings_clicked.connect(
                self.create_joints_from_rings_clicked.emit)
        widget.create_curve_and_joints_from_rings_clicked.connect(
                self.create_curve_and_joints_from_rings_clicked.emit)
        widget.rig_curve_clicked.connect(self.rig_curve_clicked.emit)

        # GenerateItemsFromFfdWidget signals
        widget.auto_skin_ffd_changed.connect(self.auto_skin_ffd_changed.emit)
        widget.ffd_right_to_left_axis_changed.connect(
                self.ffd_right_to_left_axis_changed.emit)
        widget.mirror_ffd_clicked.connect(self.mirror_ffd_clicked.emit)
        widget.generate_items_from_ffd_clicked.connect(
                self.generate_items_from_ffd_clicked.emit)
