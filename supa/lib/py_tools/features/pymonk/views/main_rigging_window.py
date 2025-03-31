from typing import List, Dict, Any, Optional

from qtpy.QtCore import Signal, QPoint

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.python.observer_pattern import (
    connect_children_signals_to_parent)
from supa.lib.py_tools.features.pymonk.views.blocks.body.pymonk_body_widget\
    import PymonkBodyWidget
from supa.lib.py_tools.features.pymonk.views.blocks.body.tabs.graph_views.\
    graph_items.graph_node import GraphNode
from supa.lib.py_tools.features.pymonk.views.blocks.headers.pymonk_header\
    import PymonkHeader
from supa.lib.py_tools.features.pymonk.views.context_menus.\
    selection_context_menu import SelectContextMenu
from supa.lib.py_tools.features.pymonk.views.dialogs.\
    _abstract_graph_view_dialog import _AbstractGraphViewDialog

from supa.lib.py_tools.features.pymonk.views.blocks.footers.\
    pymonk_footer_layout import PymonkFooterWidget
from supa.lib.py_tools.features.pymonk.views.dialogs.name_input_dialog import (
    NameInputDialog)
from supa.lib.py_tools.features.pymonk.views.dialogs.progress_overview_dialog\
    import ProgressOverviewDialog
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
        self._header = PymonkHeader(parent=self)
        self._body = PymonkBodyWidget(parent=self)
        self._footer = PymonkFooterWidget(parent=self)

        self._progress_dialog = ProgressOverviewDialog('Pymonk Log', self)

        # Create the custom logging handler
        widget_type_stretch = [(self._header, 0),
                               (self._body, 1),
                               (self._footer, 0)]
        for row, (widget, stretch) in enumerate(widget_type_stretch):
            self.layout().addWidget(widget)
            self.layout().setRowStretch(row, stretch)

        connect_children_signals_to_parent([
            self._header, self._body, self._footer], self)
        self._header.selected_asset_name_changed.connect(self.setWindowTitle)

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

    @property
    def progress_dialog(self):
        return self._progress_dialog
    # endregion

    # region Public Methods
    def enable_graph(self):
        self._body.set_enabled(True)

    def clear_graph(self):
        """Clear the QGraphicsScene"""
        self._body.clear_graph()

    def set_asset_namespaces(self, asset_namespace: List[str]):
        """Proxy method"""
        self._header.set_asset_namespaces(asset_namespace)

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

    def get_limb_type_from_user(self, limb_names) -> str:
        """
        Returns:
            User defined limb type name.
        """
        limb_type_menu = SelectContextMenu(limb_names, parent=self)
        limb_type = self.place_and_open_context_menu(limb_type_menu)
        return limb_type

    def get_asset_name(self, asset: str=Optional[str]) -> str:
        """
        Run an InputDialog to ask the User to type a name
        Args:
            asset: asset_name

        Returns:
            char name
        """
        name_dialog = NameInputDialog(name=asset, parent=self)
        if name_dialog.exec_():
            asset_name = name_dialog.textValue()
            return asset_name
        else:
            raise NameError('Unable to get character name.')

    def show_progress_dialog(self):
        self._progress_dialog.show()
    # endregion
