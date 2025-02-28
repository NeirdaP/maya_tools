from typing import List

from ._abstract_graph_view_dialog import _AbstractGraphViewDialog

from supa.lib.py_tools.features.pymonk.view._headers import PymonkHeader
from supa.lib.py_tools.features.pymonk.view.body.asset_edit_widget import (
    AssetEditWidget)
from .body.tabs.graph_views.graph_items.graph_node import GraphNode
from .dialogs.footers.pymonk_footer_layout import PymonkFooterWidget


class PymonkView(_AbstractGraphViewDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyMonk - Supamonks Python Auto rigging System (beta)'
    keep_unique = True
    icon_name = 'pymonk_yellow'

    def __init__(self):
        super().__init__()
        self.pymonk_header = PymonkHeader(parent=self)
        self.asset_edit_widget = AssetEditWidget(parent=self)
        self.pymonk_footer_widget = PymonkFooterWidget(parent=self)
        widget_type_stretch = [(self.pymonk_header, 0),
                               (self.asset_edit_widget, 1),
                               (self.pymonk_footer_widget, 0)]
        for row, (widget, stretch) in enumerate(widget_type_stretch):
            self.layout().addWidget(widget)
            self.layout().setRowStretch(row, stretch)

        self.pymonk_header.selected_asset_name_changed.connect(
                self.setWindowTitle)

    @property
    def selected_asset_name_changed(self):
        """Unused"""
        return self.pymonk_header.selected_asset_name_changed

    @property
    def create_asset_clicked(self):
        return self.pymonk_header.create_asset_clicked

    @property
    def delete_asset_clicked(self):
        return self.pymonk_header.delete_asset_clicked

    @property
    def rename_asset_clicked(self):
        return self.pymonk_header.rename_asset_clicked

    @property
    def limb_settings(self):
        return self.asset_edit_widget.limb_settings

    @property
    def limbs_graph(self):
        return self.asset_edit_widget.limbs_tab.graph

    @property
    def tab_changed(self):
        return self.asset_edit_widget.tab_changed

    @property
    def guides_graph(self):
        return self.asset_edit_widget.guides_tab.graph

    @property
    def picker_graph(self):
        return self.asset_edit_widget.picker_tab.graph

    @property
    def limbs_context_menu_requested(self):
        return self.limbs_graph.custom_context_menu_requested

    @property
    def guides_context_menu_requested(self):
        return self.limbs_graph.custom_context_menu_requested

    @property
    def graph_context_menu_requested(self):
        return self.picker_graph.custom_context_menu_requested

    @property
    def limbs_selection_changed(self):
        return self.limbs_graph.graph_selection_changed

    @property
    def guides_selection_changed(self):
        return self.guides_graph.graph_selection_changed

    @property
    def picker_selection_changed(self):
        return self.picker_graph.graph_selection_changed

    @property
    def hovered_graph_nodes(self) -> List[GraphNode]:
        return self.asset_edit_widget.hovered_graph_nodes

    def set_controller(self, controller):
        super().set_controller(controller)

        self.header.set_controller(controller)
        self.footer_widget.set_controller(controller)

    def set_asset_namespaces(self, asset_namespace: List[str]):
        self.pymonk_header.set_asset_namespaces(asset_namespace)

