from typing import List, Dict, Any

from qtpy.QtCore import Signal

from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.maya.limb_attributes import LimbAttribute
from supa.lib.py_tools.features.pymonk.view._headers import PymonkHeader
from supa.lib.py_tools.qt.widgets.graphics_views.smart_graphics_scene import (
    SmartGraphicsScene)
from ._abstract_graph_view_dialog import _AbstractGraphViewDialog
from .body.tabs.graph_views.graph_items.graph_node import GraphNode
from .body.tabs.limbs.asset_structure_buttons_widget import (
    AssetStructureButtonsWidget)
from .body.tabs.limbs.limbs_buttons_widget import LimbsButtonsWidget
from .body.tabs.limbs.pymonk_body_widget import PymonkBodyWidget
from .dialogs.footers.pymonk_footer_layout import PymonkFooterWidget
from .dialogs.widgets.limb_settings_widget import LimbSettingsWidget


class PymonkView(_AbstractGraphViewDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyMonk - Supamonks Python Auto rigging System (beta)'
    keep_unique = True
    icon_name = 'pymonk_yellow'

    # region Signals
    # PymonkHeader
    create_asset_clicked: Signal
    delete_asset_clicked: Signal
    rename_asset_clicked: Signal
    selected_asset_name_changed: Signal

    # ActorizeDialog PlaceHolders
    actorize_clicked = Signal()
    create_asset_and_guides_clicked = Signal()
    build_rig_clicked = Signal()
    unactorize_clicked = Signal()

    # SmartGraphicsScene
    graph_selection_changed: Signal

    # AssetEditWidget
    tab_changed: Signal

    # LimbsGraphicsView
    context_menu_requested: Signal

    # LimbSettingsWidget
    auto_follow_changed = Signal(bool)
    auto_mirror_changed: Signal
    left_handed_changed: Signal
    add_fk_changed: Signal
    is_fk_chain_changed: Signal
    add_ik_changed: Signal
    fk_orient_switch_changed: Signal
    fk_parent_switch_changed: Signal
    ik_parent_switch_changed: Signal
    add_ribbon_changed: Signal
    add_mid_anims_changed: Signal
    geometries_visibility_switch_changed: Signal
    segments_changed: Signal
    rig_mode_changed: Signal
    sections_changed: Signal
    aim_vector_changed: Signal
    up_vector_changed: Signal
    graph_direction_changed: Signal
    secondary_graph_direction_changed: Signal
    side_changed: Signal

    # LimbsButtonsWidget
    export_preset_clicked: Signal
    print_asset_structure_clicked: Signal
    update_limb_models_clicked: Signal
    # select_and_apply_preset_clicked: Signal
    change_limb_type_clicked: Signal

    # AssetStructureButtonsWidget
    select_and_apply_preset_clicked: Signal
    add_child_limb_on_selected_clicked: Signal
    mirror_asset_limbs_clicked: Signal
    delete_asset_limbs_clicked: Signal
    # endregion

    def __init__(self):
        super().__init__()
        self.pymonk_header = PymonkHeader(parent=self)
        self.scene = SmartGraphicsScene(parent=self)
        self.scene.setSelectionArea(self.scene.selectionArea())
        # Ensures selection is processed correctly

        self.body = PymonkBodyWidget(self.scene, parent=self)
        self.pymonk_footer_widget = PymonkFooterWidget(parent=self)
        widget_type_stretch = [(self.pymonk_header, 0),
                               (self.body, 1),
                               (self.pymonk_footer_widget, 0)]
        for row, (widget, stretch) in enumerate(widget_type_stretch):
            self.layout().addWidget(widget)
            self.layout().setRowStretch(row, stretch)

        self._extract_signals_from_header(self.pymonk_header)
        self._extract_signals_from_scene(self.scene)
        self._extract_signals_from_body(self.body)
        self._extract_signals_from_footer(self.pymonk_footer_widget)

        self.pymonk_header.selected_asset_name_changed.connect(
                self.setWindowTitle)

    # region Properties
    @property
    def hovered_graph_nodes(self) -> List[GraphNode]:
        return self.asset_edit_widget.hovered_graph_nodes

    @property
    def selected_graph_nodes(self) -> List[GraphNode]:
        return self.scene.selectedItems()

    @property
    def graphs(self):
        return self.asset_edit_widget.graphs

    @property
    def current_graph(self):
        return self.body.graph

    @property
    def create_cog(self):
        raise NotImplementedError('Please implement')

    # endregion

    # region Public Methods
    def enable_graph(self):
        self.body.setEnabled(True)
        self.body.graph.setEnabled(True)

    def set_asset_namespaces(self, asset_namespace: List[str]):
        self.pymonk_header.set_asset_namespaces(asset_namespace)

    def set_graph_minimum_size(self,grid_width: int ,grid_height: int):
        LOGGER.info(f'Setting minimum size: {grid_width}, {grid_height}')
        self.body.graph.setMinimumSize(grid_width, grid_height)

    def update_limb_settings_widgets(
            self, common_settings_dict: Dict[LimbAttribute, Any]):
        self.body.limb_settings_widget.set_widgets_value_from_dict(
                common_settings_dict)
    # endregion

    # region Private Methods
    def _extract_signals_from_header(self, widget: PymonkHeader):
        self.create_asset_clicked = widget.create_asset_clicked
        self.delete_asset_clicked = widget.delete_asset_clicked
        self.rename_asset_clicked = widget.rename_asset_clicked
        self.selected_asset_name_changed = widget.selected_asset_name_changed

    def _extract_signals_from_scene(self, widget: SmartGraphicsScene):
        self.graph_selection_changed = widget.selection_changed

    def _extract_signals_from_body(self, widget: PymonkBodyWidget):
        self.context_menu_requested = (
            widget.graph.context_menu_requested)
        self._extract_signals_from_asset_structure_buttons_widget(
                widget.structure_buttons)
        self._extract_signals_from_limb_settings_widget(
                widget.limb_settings_widget)
        self._extract_signals_from_limbs_button_widget(
                widget.limbs_button_widget)

    def _extract_signals_from_asset_structure_buttons_widget(
            self, widget: AssetStructureButtonsWidget):
        self.select_and_apply_preset_clicked = (
            widget.select_and_apply_preset_clicked)
        self.add_child_limb_on_selected_clicked = (
            widget.add_child_limb_on_selected_clicked)
        self.mirror_asset_limbs_clicked = widget.mirror_asset_limbs_clicked
        self.delete_asset_limbs_clicked = widget.delete_asset_limbs_clicked

    def _extract_signals_from_limb_settings_widget(self,
                                                   widget: LimbSettingsWidget):
        self.limbs_attribute_changed = widget.limbs_attribute_changed
        # self.auto_follow_changed = widget.auto_follow_changed
        # # widget.auto_mirror_changed.connect(self.handle_auto_follow)
        # self.auto_mirror_changed = widget.auto_mirror_changed
        # self.left_handed_changed = widget.left_handed_changed
        # self.add_fk_changed = widget.add_fk_changed
        # self.is_fk_chain_changed = widget.is_fk_chain_changed
        # self.add_ik_changed = widget.add_ik_changed
        # self.fk_orient_switch_changed = widget.fk_orient_switch_changed
        # self.fk_parent_switch_changed = widget.fk_parent_switch_changed
        # self.ik_parent_switch_changed = widget.ik_parent_switch_changed
        # self.add_ribbon_changed = widget.add_ribbon_changed
        # self.add_mid_anims_changed = widget.add_mid_anims_changed
        # self.geometries_visibility_switch_changed = (
        #     widget.geometries_visibility_switch_changed)
        # self.segments_changed = widget.segments_changed
        # self.rig_mode_changed = widget.rig_mode_changed
        # self.sections_changed = widget.sections_changed
        # self.aim_vector_changed = widget.aim_vector_changed
        # self.up_vector_changed = widget.up_vector_changed
        # self.graph_direction_changed = widget.graph_direction_changed
        # self.secondary_graph_direction_changed = (
        #     widget.secondary_graph_direction_changed)
        # self.side_changed = widget.side_changed

    def handle_auto_follow(self, value):
        LOGGER.info(f'handle_auto_follow: value: {value}')
        self.auto_follow_changed.emit(value)

    def _extract_signals_from_limbs_button_widget(self,
                                                  widget: LimbsButtonsWidget):
        self.export_preset_clicked: Signal = widget.export_preset_clicked
        self.print_asset_structure_clicked: Signal = (
            widget.print_asset_structure_clicked)
        self.update_limb_models_clicked: Signal = (
            widget.update_limb_models_clicked)
        # self.select_and_apply_preset_clicked: Signal = (
        #     widget.select_and_apply_preset_clicked)
        self.change_limb_type_clicked: Signal = widget.change_limb_type_clicked

    def _extract_signals_from_footer(self, widget: PymonkFooterWidget):
        pass
    # endregion
