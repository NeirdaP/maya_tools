from typing import List, Dict, Any

from qtpy.QtCore import Signal, QPoint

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
from supa.lib.py_tools.features.pymonk.view.body.pymonk_body_widget import PymonkBodyWidget
from .dialogs.footers.pymonk_footer_layout import PymonkFooterWidget
from .dialogs.widgets.limb_settings_widget import LimbSettingsWidget
from .utils import LimbAttributeChange


class PymonkView(_AbstractGraphViewDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyMonk - Supamonks Python Auto rigging System (beta)'
    keep_unique = True
    icon_name = 'pymonk_yellow'

    # region Signals
    # PymonkHeader
    create_asset_clicked = Signal()
    delete_asset_clicked = Signal()
    rename_asset_clicked = Signal()
    selected_asset_name_changed: Signal

    # ActorizeDialog PlaceHolders
    actorize_clicked = Signal()
    create_asset_and_guides_clicked = Signal()
    build_rig_clicked = Signal()
    unactorize_clicked = Signal()

    # SmartGraphicsScene
    graph_selection_changed = Signal(list)

    # AssetEditWidget
    tab_changed: Signal

    # LimbsGraphicsView
    context_menu_requested = Signal(QPoint)

    # LimbSettingsWidget
    limbs_attribute_changed = Signal(LimbAttributeChange)

    # LimbsButtonsWidget
    export_preset_clicked = Signal()
    print_asset_structure_clicked = Signal()
    update_limb_models_clicked = Signal()
    # select_and_apply_preset_clicked = Signal()
    change_limb_type_clicked = Signal()

    # AssetStructureButtonsWidget
    select_and_apply_preset_clicked = Signal()
    add_child_limb_on_selected_clicked = Signal()
    mirror_asset_limbs_clicked = Signal()
    delete_asset_limbs_clicked = Signal()

    # PymonkFooterWidget
    refresh_clicked = Signal()
    fit_view_clicked = Signal()
    set_background_clicked = Signal()
    select_additional_anims_clicked = Signal()
    show_log_clicked = Signal()
    # endregion

    def __init__(self):
        super().__init__()
        self.pymonk_header = PymonkHeader(parent=self)

        self.scene = SmartGraphicsScene(parent=self)
        self.scene.setSelectionArea(self.scene.selectionArea())

        self.body = PymonkBodyWidget(self.scene, parent=self)

        self.pymonk_footer_widget = PymonkFooterWidget(parent=self)

        widget_type_stretch = [(self.pymonk_header, 0),
                               (self.body, 1),
                               (self.pymonk_footer_widget, 0)]
        for row, (widget, stretch) in enumerate(widget_type_stretch):
            self.layout().addWidget(widget)
            self.layout().setRowStretch(row, stretch)

        self._extract_signals_from_header(self.pymonk_header)
        self._connect_signals_from_scene(self.scene)
        self._connect_signals_from_body(self.body)
        self._connect_signals_from_footer(self.pymonk_footer_widget)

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
        """Not currently used with Pymonk View"""
        # raise NotImplementedError('Please implement')
        return False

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

    def update_limb_label(self, limb_models: List[str]):
        self.body.limb_settings_widget.update_limb_label(limb_models)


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

    def _connect_signals_from_scene(self, widget: SmartGraphicsScene):
        widget.selection_changed.connect(self.graph_selection_changed)

    def _connect_signals_from_body(self, widget: PymonkBodyWidget):
        widget.graph.context_menu_requested.connect(
                self.context_menu_requested)
        self._connect_signals_from_asset_structure_buttons_widget(
                widget.structure_buttons)
        self._connect_signals_from_limb_settings_widget(
                widget.limb_settings_widget)
        self._connect_signals_from_limbs_button_widget(
                widget.limbs_button_widget)

    def _connect_signals_from_asset_structure_buttons_widget(
            self, widget: AssetStructureButtonsWidget):
        widget.select_and_apply_preset_clicked.connect(
                self.select_and_apply_preset_clicked)
        widget.add_child_limb_on_selected_clicked.connect(
                self.add_child_limb_on_selected_clicked)
        widget.mirror_asset_limbs_clicked.connect(
                self.mirror_asset_limbs_clicked)
        widget.delete_asset_limbs_clicked.connect(
                self.delete_asset_limbs_clicked)

    def _connect_signals_from_limb_settings_widget(self,
                                                   widget: LimbSettingsWidget):
        widget.limbs_attribute_changed.connect(self.limbs_attribute_changed)

    def _connect_signals_from_limbs_button_widget(self,
                                                  widget: LimbsButtonsWidget):
        widget.export_preset_clicked.connect(self.export_preset_clicked)
        widget.print_asset_structure_clicked.connect(
                self.print_asset_structure_clicked)
        widget.update_limb_models_clicked.connect(
                self.update_limb_models_clicked)
        # self.select_and_apply_preset_clicked: Signal = (
        #     widget.select_and_apply_preset_clicked)
        widget.change_limb_type_clicked.connect(self.change_limb_type_clicked)

    def _connect_signals_from_footer(self, widget: PymonkFooterWidget):
        widget.refresh_clicked.connect(self.refresh_clicked)
        widget.fit_view_clicked.connect(self.fit_view_clicked)
        widget.set_background_clicked.connect(self.set_background_clicked)
        widget.select_additional_anims_clicked.connect(
                self.select_additional_anims_clicked)
        widget.show_log_clicked.connect(self.show_log_clicked)

    # endregion
