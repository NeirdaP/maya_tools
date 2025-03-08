from typing import List

from qtpy.QtWidgets import QTabWidget
from qtpy.QtCore import Signal

from supa.lib.py_tools.features.pymonk.view.body._abstract_asset_edit_widget \
    import _AbstractAssetEditWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    graph_node import GraphNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.guides.guides_tab_widget\
    import GuidesTabWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.limbs.limbs_tab_widget\
    import LimbsTabWidget
from supa.lib.py_tools.qt.widgets.graphics_views.smart_graphics_scene import \
    SmartGraphicsScene


class AssetEditWidget(_AbstractAssetEditWidget):
    """
    QWidget that includes several graph widgets gathered into a common
    QTabWidget
    - A LimbGraphWidget
    - A GuidesGraphWidget
    - An AnimPickerGraph (inherited)
    """
    tab_changed = Signal()

    def __init__(self, scene, parent=None):
        super().__init__(scene, parent=parent)

        self._current_tab_index = 0
        # Set to False in order to disable Auto Refresh when changing tab
        # (need to implement the self._refresh state update manually if so).
        self._refresh = True

        self.limb_tab_widget = LimbsTabWidget(scene, parent=self)

        # Tabs ----------------------------------------------------------------
        self._tabs = (self.limb_tab_widget,
                      # GuidesTabWidget(scene, parent=self),
                      # self._anim_picker_tab_widget
                      )

        tab_widget = QTabWidget(parent=self)
        [tab_widget.addTab(_, _.tab_label) for _ in self._tabs]
        tab_widget.currentChanged.connect(self.emit_graph_changed)

        self.layout().addWidget(tab_widget, 0, 1)

    @property
    def current_tab(self):
        return self._tabs[self._current_tab_index]

    @property
    def current_graph(self):
        return self.current_tab.graph

    @property
    def limb_settings(self):
        return None
        # return self.limbs_tab.limb_settings_widget

    @property
    def custom_context_menu_requested(self):
        return self.current_graph.custom_context_menu_requested

    @property
    def hovered_graph_nodes(self) -> List[GraphNode]:
        return self.current_graph.hovered_graph_nodes

    def initialize(self):
        self.setEnabled(True)
        for tab in self._tabs:
            tab.graph.initialize()

    def set_read_only(self, state):
        for tab in self._tabs:
            tab.graph.set_read_only(state)

    def emit_graph_changed(self, index: int):
        self._current_tab_index = index
        self.tab_changed.emit()
