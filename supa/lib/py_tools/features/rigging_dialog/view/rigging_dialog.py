from qtpy.QtWidgets import QVBoxLayout

from supa.lib.py_tools.abstract_mvc_package.view import (AbstractMVCDialog,
                                                         AbstractMVCWidget)
from supa.lib.py_tools.features.rigging_dialog.view.settings_layout import (
    SettingsLayout, MenusLayout, ScaleAndMirrorPlaneLayout,
    ParentAndOrientLayout)
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget import (
    TabsWidget, CreateFromComponentsWidget, UpdateShapeWidget,
    GenerateItemsFromFfdWidget)
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    import (ButtonsLayout, SnapItemsWidget, DisplayWidget, CreateWidget,
            RivetsWidget)
from supa.lib.py_tools.qt.widgets.curve_tools_widget import CurveToolsWidget
from supa.lib.py_tools.qt.widgets.generate_from_curve_widget import \
    GenerateFromCurveWidget

from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class RiggingDialog(AbstractMVCDialog):
    """
    Rigging Dialog
    """
    ui_name = 'rigging_dialog'

    def __init__(self):
        super().__init__()
        self.setLayout(QVBoxLayout())
        widget = RiggingWidget()
        self.layout().addWidget(widget)

        self._extract_signals_from_widget(widget)

    def set_create_from_components_controller(self, controller):
        self.widget.set_create_from_components_controller(controller)

    def get_create_from_components_view(self):
        return self.widget.get_create_from_components_view()

    def _extract_signals_from_widget(self, widget: 'RiggingWidget'):
        # SettingsLayout
        # MenusLayout
        _: MenusLayout = widget.creation_settings_layout.menus_layout
        self._extract_menus_layout_signals(_)

        # TabsWidget
        _: TabsWidget = widget.tab_widget
        self._extract_signals_from_create_from_components_widget(
                _.create_from_components_widget)
        self._extra_signals_from_update_shape_widget(_.update_shape_widget)
        self._extract_signals_from_curve_tools_widget(_.rig_curve_widget)

        self._extract_signals_from_generate_from_curve_widget(
                _.rig_curve_widget.generate_from_curve_widget)

        self._extract_signals_from_generate_items_from_ffd_widget(
                _.generate_items_from_ffd_ui)

        # CreateWidget
        _: CreateWidget = widget.tab_widget.create_widget
        self._extract_signals_from_buttons_layout(_.buttons_layout)
        self._extract_signals_from_snap_items_widget(_.snap_items_widget)
        self._extract_signals_from_display_widget(_.display_widget)
        self._extract_signals_from_rivets_widget(_.rivets_widget)

        # SettingsLayout
        _ = widget.creation_settings_layout
        self._extract_signals_from_scale_and_mirror_plane_layout(
                _.scale_and_mirror_plane_layout)

        self._extract_signals_from_parent_and_orient_layout(
                _.parent_and_orient_layout)

    def _extract_menus_layout_signals(self, layout: MenusLayout):
        """Extract signals from menus_layout"""
        self.transform_type_changed = layout.transform_type_changed
        self.shape_type_changed = layout.shape_type_changed
        self.shape_preset_changed = layout.shape_preset_changed
        self.aim_axis_changed = layout.aim_axis_changed
        self.up_axis_changed = layout.up_axis_changed
        self.rig_mode_changed = layout.rig_mode_changed
        self.naming_convention_changed = layout.naming_convention_changed

    def _extract_signals_from_buttons_layout(self, layout: ButtonsLayout):
        """Extract signals from buttons_layout"""
        self.create_dag_node_clicked = layout.create_dag_node_clicked
        self.create_multiple_dag_nodes_clicked = (
            layout.create_multiple_dag_nodes_clicked)

    def _extract_signals_from_create_from_components_widget(
            self, widget: CreateFromComponentsWidget):
        """Extract signals from create_from_components_widget"""
        self.add_loop_clicked = widget.add_loop_clicked
        self.remove_loop_clicked = widget.remove_loop_clicked
        self.reset_loops_clicked = widget.reset_loops_clicked
        self.reselect_loop_clicked = widget.reselect_loop_clicked
        self.add_up_clicked = widget.add_up_clicked
        self.remove_up_clicked = widget.remove_up_clicked
        self.reset_ups_clicked = widget.reset_ups_clicked
        self.reselect_up_clicked = widget.reselect_up_clicked
        self.generate_items_from_loops_clicked = (
            widget.generate_items_from_loops_clicked)

    def _extra_signals_from_update_shape_widget(self,
                                                widget: UpdateShapeWidget):
        self.update_shape_from_preset_clicked = (
            widget.update_shape_from_preset_clicked)
        self.update_shape_with_locator_clicked = (
            widget.update_shape_with_locator_clicked)
        self.update_shape_from_last_selected_clicked = (
            widget.update_shape_from_last_selected_clicked)
        self.update_shape_from_vertices_clicked = (
            widget.update_shape_from_vertices_clicked)
        self.select_cvs_clicked = widget.select_cvs_clicked
        self.export_shape_data_clicked = widget.export_shape_data_clicked
        self.import_shape_data_clicked = widget.import_shape_data_clicked
        self.replace_shape_changed = widget.replace_shape_changed

    def _extract_signals_from_scale_and_mirror_plane_layout(
            self, widget: ScaleAndMirrorPlaneLayout):
        self.set_shapes_color_clicked = (
            widget.set_shapes_color_clicked)
        self.set_shapes_scale_clicked = (
            widget.set_shapes_scale_clicked)

    def _extract_signals_from_parent_and_orient_layout(
            self, widget: ParentAndOrientLayout):
        self.show_local_axes_changed = widget.show_local_axes_changed
        self.auto_parent_changed = widget.auto_parent_changed
        self.auto_orient_changed = widget.auto_orient_changed
        self.auto_rig_changed = widget.auto_rig_changed
        self.auto_color_changed = widget.auto_color_changed

    def _extract_signals_from_snap_items_widget(self, widget: SnapItemsWidget):
        self.snap_items_clicked = widget.snap_items_clicked

    def _extract_signals_from_display_widget(self, widget: DisplayWidget):
        # self.snap_items_clicked = widget.snap_items_clicked
        self.show_local_axes_changed = widget.show_local_axes_changed
        self.auto_parent_changed = widget.auto_parent_changed
        self.auto_orient_changed = widget.auto_orient_changed
        self.auto_rig_changed = widget.auto_rig_changed
        self.auto_color_changed = widget.auto_color_changed
        self.show_joint_orient_clicked = widget.show_joint_orient_clicked
        self.hide_joint_orient_clicked = widget.hide_joint_orient_clicked
        self.show_local_rotation_axes_clicked = (
            widget.show_local_rotation_axes_clicked)
        self.hide_local_rotation_axes_clicked = (
            widget.hide_local_rotation_axes_clicked)
        self.show_rotate_order_clicked = widget.show_rotate_order_clicked
        self.normal_display_clicked = widget.normal_display_clicked
        self.template_display_clicked = widget.template_display_clicked
        self.reference_display_clicked = widget.reference_display_clicked

    def _extract_signals_from_rivets_widget(self, widget: RivetsWidget):
        pass

    def _extract_signals_from_curve_tools_widget(self,
                                                 widget: CurveToolsWidget):
        self.create_curve_from_rings_clicked = (
            widget.create_curve_from_rings_clicked)
        self.create_joints_from_rings_clicked = (
            widget.create_joints_from_rings_clicked)
        self.create_curve_and_joints_from_rings_clicked = (
            widget.create_curve_and_joints_from_rings_clicked)
        self.rig_curve_clicked = widget.rig_curve_clicked

    def _extract_signals_from_generate_from_curve_widget(
            self, widget: GenerateFromCurveWidget):
        self.create_chain_from_curve_clicked = (
            widget.create_chain_from_curve_clicked)
        self.create_curve_from_chain_clicked = (
            widget.create_curve_from_chain_clicked)

    def _extract_signals_from_generate_items_from_ffd_widget(
            self, widget: GenerateItemsFromFfdWidget):
        self.auto_skin_ffd_changed = widget.auto_skin_ffd_changed
        self.ffd_right_to_left_axis_changed = (
            widget.ffd_right_to_left_axis_changed)
        self.mirror_ffd_clicked = widget.mirror_ffd_clicked
        self.generate_items_from_ffd_clicked = (
            widget.generate_items_from_ffd_clicked)


class RiggingWidget(AbstractMVCWidget):

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        icon = SmartIcon('gears', parent=self)
        self.setWindowIcon(icon)
        self.setLayout(QVBoxLayout())

        self.creation_settings_layout: SettingsLayout = SettingsLayout()

        self.tab_widget: TabsWidget = TabsWidget(self)

        self.layout().addLayout(self.creation_settings_layout)
        self.layout().addWidget(self.tab_widget)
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
