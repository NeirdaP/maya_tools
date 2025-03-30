from typing import List, Dict, Any

from qtpy.QtCore import Signal, QPoint

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from supa.lib.py_tools.features.pymonk.views.blocks.body.pymonk_body_widget\
    import PymonkBodyWidget
from supa.lib.py_tools.features.pymonk.views.blocks.body.tabs.graph_views.\
    graph_items.graph_node import GraphNode
from supa.lib.py_tools.features.pymonk.views.blocks.headers.pymonk_header\
    import PymonkHeader
from supa.lib.py_tools.features.pymonk.views.context_menus.selection_context_menu import \
    SelectContextMenu
from supa.lib.py_tools.features.pymonk.views.dialogs.\
    _abstract_graph_view_dialog import _AbstractGraphViewDialog

from supa.lib.py_tools.features.pymonk.views.blocks.footers.\
    pymonk_footer_layout import PymonkFooterWidget
from supa.lib.py_tools.features.pymonk.views.utils import LimbAttributeChange


class MainRiggingWindow(_AbstractGraphViewDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyMonk - Supamonks Python Auto rigging System (beta)'
    icon_name = 'pymonk_yellow'

    # region Signals
    # PymonkHeader
    create_asset_clicked = Signal()
    delete_asset_clicked = Signal()
    rename_asset_clicked = Signal()
    selected_asset_name_changed = Signal(str)

    # ActorizeDialog PlaceHolders
    actorize_clicked = Signal()
    create_asset_and_guides_clicked = Signal()
    build_rig_clicked = Signal()
    unactorize_clicked = Signal()

    # PymonkBodyWidget
    graph_selection_changed = Signal(list)
    select_and_apply_preset_clicked = Signal()
    add_child_limb_on_selected_clicked = Signal()
    mirror_asset_limbs_clicked = Signal()
    delete_asset_limbs_clicked = Signal()
    limbs_attribute_changed = Signal(LimbAttributeChange)
    export_preset_clicked = Signal()
    print_asset_structure_clicked = Signal()
    update_limb_models_clicked = Signal()
    change_limb_type_clicked = Signal()

    # LimbsGraphicsView
    context_menu_requested = Signal(QPoint)

    # PymonkFooterWidget
    refresh_clicked = Signal()
    fit_view_clicked = Signal()
    set_background_clicked = Signal()
    select_additional_anims_clicked = Signal()
    show_log_clicked = Signal()

    print_guides_matrix_clicked = Signal()
    # endregion

    def __init__(self):
        super().__init__()
        self._pymonk_header = PymonkHeader(parent=self)
        self._body = PymonkBodyWidget(parent=self)
        self._pymonk_footer_widget = PymonkFooterWidget(parent=self)

        widget_type_stretch = [(self._pymonk_header, 0),
                               (self._body, 1),
                               (self._pymonk_footer_widget, 0)]
        for row, (widget, stretch) in enumerate(widget_type_stretch):
            self.layout().addWidget(widget)
            self.layout().setRowStretch(row, stretch)

        self._connect_signals_from_header(self._pymonk_header)
        self._connect_signals_from_body(self._body)
        self._connect_signals_from_footer(self._pymonk_footer_widget)

    # region Properties
    @property
    def hovered_graph_nodes(self) -> List[GraphNode]:
        return self.asset_edit_widget.hovered_graph_nodes

    @property
    def selected_graph_nodes(self) -> List[GraphNode]:
        return self._scene.selectedItems()

    @property
    def graphs(self):
        return self.asset_edit_widget.graphs

    @property
    def current_graph(self):
        return self.body.graph

    @property
    def create_cog(self):
        """Not currently used with Pymonk View"""
        LOGGER.warning('PymonkView has no create_cog widget. Returning False.')
        return False
    # endregion

    # region Public Methods
    def enable_graph(self):
        self._body.set_enabled(True)

    def clear_graph(self):
        """Clear the QGraphicsScene"""
        self._body.clear_graph()

    def set_asset_namespaces(self, asset_namespace: List[str]):
        """Proxy method"""
        self._pymonk_header.set_asset_namespaces(asset_namespace)

    def set_graph_minimum_size(self,grid_width: int ,grid_height: int):
        """PRoxy method"""
        LOGGER.info(f'Setting minimum size: {grid_width}, {grid_height}')
        self._body.graph.setMinimumSize(grid_width, grid_height)

    def update_limb_label(self, limb_models: List[str]):
        """Proxy method"""
        self._body.update_limb_label(limb_models)

    def update_limb_settings_widgets(
            self, common_settings_dict: Dict[CustomAttribute, Any]):
        """Proxy method"""
        self._body.update_limb_settings_widgets(common_settings_dict)

    def get_user_limb_type(self, limb_names) -> str:
        """
        Returns:
            User defined limb type name.
        """
        limb_type_menu = SelectContextMenu(limb_names)
        limb_type = self.place_and_open_context_menu(limb_type_menu)
        return limb_type
    # endregion

    # region Private Methods
    def _connect_signals_from_header(self, widget: PymonkHeader):
        widget.create_asset_clicked.connect(self.create_asset_clicked)
        widget.delete_asset_clicked.connect(self.delete_asset_clicked)
        widget.rename_asset_clicked.connect(self.rename_asset_clicked)
        widget.selected_asset_name_changed.connect(
                self.selected_asset_name_changed)
        widget.selected_asset_name_changed.connect(self.setWindowTitle)

    def _connect_signals_from_body(self, widget: PymonkBodyWidget):
        widget.graph_selection_changed.connect(self.graph_selection_changed)

        widget.select_and_apply_preset_clicked.connect(
                self.select_and_apply_preset_clicked)
        widget.add_child_limb_on_selected_clicked.connect(
                self.add_child_limb_on_selected_clicked)
        widget.mirror_asset_limbs_clicked.connect(
                self.mirror_asset_limbs_clicked)
        widget.delete_asset_limbs_clicked.connect(
                self.delete_asset_limbs_clicked)

        widget.limbs_attribute_changed.connect(self.limbs_attribute_changed)

        widget.export_preset_clicked.connect(self.export_preset_clicked)
        widget.print_asset_structure_clicked.connect(
                self.print_asset_structure_clicked)
        widget.update_limb_models_clicked.connect(
                self.update_limb_models_clicked)
        # self.select_and_apply_preset_clicked: Signal = (
        #     widget.select_and_apply_preset_clicked)
        widget.change_limb_type_clicked.connect(self.change_limb_type_clicked)

        # widget.graph.context_menu_requested.connect(
        #         self.context_menu_requested)

    def _connect_signals_from_footer(self, widget: PymonkFooterWidget):
        widget.refresh_clicked.connect(self.refresh_clicked)
        widget.fit_view_clicked.connect(self.fit_view_clicked)
        widget.set_background_clicked.connect(self.set_background_clicked)
        widget.select_additional_anims_clicked.connect(
                self.select_additional_anims_clicked)
        widget.show_log_clicked.connect(self.show_log_clicked)
    # endregion
