from typing import List, Dict, Optional, Type

from qtpy.QtCore import Signal

from smks_core.src.colors.enums import RGBColor
from smks_core.src.logging import LOGGER
from supa.lib.py_tools.qt.widgets.graphics_views.smart_graphics_scene import \
    SmartGraphicsScene
from ._abstract_graph_view_dialog import _AbstractGraphViewDialog

from supa.lib.py_tools.features.pymonk.view._headers import PymonkHeader
from supa.lib.py_tools.features.pymonk.view.body.asset_edit_widget import (
    AssetEditWidget)
from .body.tabs.graph_views.graph_items.badge_graph_nodes import BadgeGraphNode
from .body.tabs.graph_views.graph_items.graph_node import GraphNode
from .body.tabs.graph_views.graph_items.limb_graph_nodes import LimbNode
from .body.tabs.guides.guides_graphics_view import GuidesGraphicsView
from .body.tabs.limbs.limbs_buttons_widget import LimbsButtonsWidget
from .body.tabs.limbs.limbs_graphics_view import LimbsGraphicsView
from .body.tabs.picker.picker_graphics_view import PickerGraphicsView
from .dialogs.footers.pymonk_footer_layout import PymonkFooterWidget
from .dialogs.widgets.limb_settings_widget import LimbSettingsWidget


class PymonkView(_AbstractGraphViewDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyMonk - Supamonks Python Auto rigging System (beta)'
    keep_unique = True
    icon_name = 'pymonk_yellow'

    def __init__(self):
        super().__init__()
        self.pymonk_header = PymonkHeader(parent=self)
        scene = SmartGraphicsScene(parent=self)
        self.asset_edit_widget: AssetEditWidget = AssetEditWidget(scene,
                                                                  parent=self)
        self.pymonk_footer_widget = PymonkFooterWidget(parent=self)
        widget_type_stretch = [(self.pymonk_header, 0),
                               (self.asset_edit_widget, 1),
                               (self.pymonk_footer_widget, 0)]
        for row, (widget, stretch) in enumerate(widget_type_stretch):
            self.layout().addWidget(widget)
            self.layout().setRowStretch(row, stretch)

        self._extract_signals_from_header(self.pymonk_header)
        self._extract_signals_from_body(self.asset_edit_widget)
        self._extract_signals_from_footer(self.pymonk_footer_widget)

        self.pymonk_header.selected_asset_name_changed.connect(
                self.setWindowTitle)

    @property
    def hovered_graph_nodes(self) -> List[GraphNode]:
        return self.asset_edit_widget.hovered_graph_nodes

    def create_limb_node(self, parent: Optional[GraphNode]=None) -> LimbNode:
        return self.current_graph.create_limb_node(parent=parent)

    def draw_relationship(self, parent: GraphNode, child: GraphNode,
                          color: RGBColor):
        self.current_graph.draw_edge(parent, child, color)

    def add_badge(self, badge_type: Type[BadgeGraphNode],
                  parent: GraphNode) -> BadgeGraphNode:
        return self.current_graph.add_badge(badge_type, parent)

    # region Public Methods
    # def set_controller(self, controller):
    #     super().set_controller(controller)
    #
    #     self.header.set_controller(controller)
    #     self.footer_widget.set_controller(controller)

    @property
    def graphs(self):
        return self.asset_edit_widget.graphs

    @property
    def current_graph(self):
        return self.asset_edit_widget.current_graph

    def initialize(self):
        """Update character instances combo box."""
        self.asset_edit_widget.initialize()

    def set_read_only(self, state: bool):
        self.asset_edit_widget.set_read_only(state)

    def set_asset_namespaces(self, asset_namespace: List[str]):
        self.pymonk_header.set_asset_namespaces(asset_namespace)
    # endregion

    # region Private Methods
    def _extract_signals_from_header(self, widget: PymonkHeader):
        self.create_asset_clicked: Signal = widget.create_asset_clicked
        self.delete_asset_clicked: Signal = widget.delete_asset_clicked
        self.rename_asset_clicked: Signal = widget.rename_asset_clicked
        self.selected_asset_name_changed: Signal = (
            widget.selected_asset_name_changed)

    def _extract_signals_from_body(self, widget: AssetEditWidget):
        self.tab_changed: Signal = widget.tab_changed
        # self._extract_signals_from_limbs_graph(widget.limbs_tab.graph)
        # self._extract_signals_from_guides_graph(widget.guides_tab.graph)
        # self._extract_signals_from_picker_graph(widget.picker_tab.graph)
        # self._extract_signals_from_limb_settings_widget(widget.limb_settings)
        self._extract_signals_from_limbs_button_widget(
                widget.limb_tab_widget.limbs_button_widget)

    def _extract_signals_from_limbs_graph(self, widget: LimbsGraphicsView):
        # self.limbs_context_menu_requested: Signal = (
        #     widget.custom_context_menu_requested)
        # self.limbs_selection_changed: Signal = widget.selection_changed
        # self.limb_node_added: Signal = widget.node_added
        pass

    def _extract_signals_from_guides_graph(self, widget: GuidesGraphicsView):
        # self.guides_context_menu_requested: Signal = (
        #     widget.custom_context_menu_requested)
        # self.guides_selection_changed: Signal = widget.selection_changed
        # self.guide_node_added: Signal = widget.node_added
        pass

    def _extract_signals_from_picker_graph(self, widget: PickerGraphicsView):
        # self.picker_context_menu_requested: Signal = (
        #     widget.custom_context_menu_requested)
        # self.picker_selection_changed: Signal = widget.selection_changed
        # self.picker_node_added: Signal = widget.node_added
        pass

    def _extract_signals_from_limb_settings_widget(self,
                                                   widget: LimbSettingsWidget):
        self.auto_follow_changed: Signal = widget.auto_follow_changed
        self.auto_mirror_changed: Signal = widget.auto_mirror_changed
        self.left_handed_changed: Signal = widget.left_handed_changed
        self.add_fk_changed: Signal = widget.add_fk_changed
        self.is_fk_chain_changed: Signal = widget.is_fk_chain_changed
        self.add_ik_changed: Signal = widget.add_ik_changed
        self.fk_orient_switch_changed: Signal = widget.fk_orient_switch_changed
        self.fk_parent_switch_changed: Signal = widget.fk_parent_switch_changed
        self.ik_parent_switch_changed: Signal = widget.ik_parent_switch_changed
        self.add_ribbon_changed: Signal = widget.add_ribbon_changed
        self.add_mid_anims_changed: Signal = widget.add_mid_anims_changed
        self.geometries_visibility_switch_changed: Signal = (
            widget.geometries_visibility_switch_changed)
        self.segments_changed: Signal = widget.segments_changed
        self.rig_mode_changed: Signal = widget.rig_mode_changed
        self.sections_changed: Signal = widget.sections_changed
        self.aim_vector_changed: Signal = widget.aim_vector_changed
        self.up_vector_changed: Signal = widget.up_vector_changed
        self.graph_direction_changed: Signal = widget.graph_direction_changed
        self.secondary_graph_direction_changed: Signal = (
            widget.secondary_graph_direction_changed)
        self.side_changed: Signal = widget.side_changed
        self.apply_settings_clicked: Signal = widget.apply_settings_clicked

    def _extract_signals_from_limbs_button_widget(self,
                                                  widget: LimbsButtonsWidget):
        self.export_preset_clicked: Signal = widget.export_preset_clicked
        self.print_asset_structure_clicked: Signal = (
            widget.print_asset_structure_clicked)
        self.update_limb_models_clicked: Signal = (
            widget.update_limb_models_clicked)
        self.select_and_apply_preset_clicked: Signal = (
            widget.select_and_apply_preset_clicked)
        self.change_limb_type_clicked: Signal = widget.change_limb_type_clicked

    def _extract_signals_from_footer(self, widget: PymonkFooterWidget):
        pass
    # endregion
