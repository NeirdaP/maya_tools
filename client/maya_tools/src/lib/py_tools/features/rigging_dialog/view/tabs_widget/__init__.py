from pymel.core.nodetypes import Transform
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QTabWidget

from smks_core.src.python.functions import get_tool_tip_from_function
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.observer_pattern import (
    connect_child_signals_to_parent_signals)
from smks_core.src.qt.blocks.curve_tools_widget import CurveToolsWidget
# from smks_core.src.qt.blocks import CurveToolsWidget
from smks_core.src.qt.signals import ItemChange
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from maya_tools.src.lib.py_tools.features.rigging_dialog.view.tabs_widget.\
    create_from_components_widget import CreateFromComponentsWidget
from maya_tools.src.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    import CreateWidget
from maya_tools.src.lib.py_tools.features.rigging_dialog.view.tabs_widget\
    .generate_from_ffd_widget import GenerateItemsFromFfdWidget
from maya_tools.src.lib.py_tools.features.rigging_dialog.view.tabs_widget.\
    rig_selected_widget import RigSelectedWidget
from maya_tools.src.lib.py_tools.features.rigging_dialog.view.tabs_widget.\
    update_shape_widget import UpdateShapeWidget


class TabsWidget(QTabWidget):
    # CreateWidget signals
    create_dag_node_clicked = Signal()
    snap_items_clicked = Signal()
    snap_targets_changed = Signal()
    auto_show_local_axes_changed = Signal(bool)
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
    ref_item_changed = Signal(ItemChange)
    cancel_null_state_changed = Signal(bool)
    create_rivet_clicked = Signal()
    create_riveted_anim_clicked = Signal()
    link_to_rivet_on_plane_clicked = Signal()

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
    controller_changed = Signal(Transform)

    # RigSelectedWidget signals
    rig_selected_transforms_clicked = Signal()
    orient_selected_items_clicked = Signal()
    auto_up_axis_vec_changed = Signal(Vector3)
    create_nulls_clicked = Signal()
    create_cancel_nulls_clicked = Signal()
    add_squash_clicked = Signal()

    # CurveToolsWidget signals
    create_curve_from_rings_clicked = Signal()
    create_joints_from_rings_clicked = Signal()
    create_curve_and_joints_from_rings_clicked = Signal()
    rig_curve_clicked = Signal()
    create_chain_from_curve_clicked = Signal()
    create_curve_from_chain_clicked = Signal()

    # GenerateItemsFromFfdWidget signals
    auto_skin_ffd_changed = Signal(bool)
    ffd_right_to_left_axis_changed = Signal(Vector3)
    mirror_ffd_clicked = Signal()
    generate_items_from_ffd_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._tabs = []

        self._create_widget = CreateWidget()
        self._create_from_components_widget = CreateFromComponentsWidget()
        self._update_shape_widget = UpdateShapeWidget()
        self._rig_selected_widget = RigSelectedWidget()
        self._curve_tools_widget = CurveToolsWidget()
        self._generate_items_from_ffd_widget = GenerateItemsFromFfdWidget()

        settings = [
            (self._create_widget, 'create'),
            (self._create_from_components_widget, 'loops'),
            (self._update_shape_widget, 'shapes'),
            (self._rig_selected_widget, 'rig'),
            (self._curve_tools_widget, 'curve'),
            (self._generate_items_from_ffd_widget, 'ffd'),
        ]
        for widget, icon_name in settings:
            connect_child_signals_to_parent_signals(widget, self)
            self._add_widget(widget, icon_name)

    # region Properties
    @property
    def tabs(self):
        return self._tabs
    # endregion

    # region Public Methods
    def set_loop_length(self, length: int):
        self._create_from_components_widget.set_loop_length(length)

    def set_up_length(self, length: int):
        self._create_from_components_widget.set_up_length(length)

    def set_loop_select_index(self, index):
        self._create_from_components_widget.set_loop_select_index(index)

    def set_up_select_index(self, index):
        self._create_from_components_widget.set_up_select_index(index)
    # endregion

    # region Private Methods
    def _add_widget(self, widget, icon_name):
        index = len(self._tabs)
        self.addTab(widget, SmartIcon(icon_name), '')
        self.setTabToolTip(index, get_tool_tip_from_function(widget))
        self._tabs.append(widget)
    # endregion
