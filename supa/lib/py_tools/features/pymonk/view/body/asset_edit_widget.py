from typing import List

from qtpy.QtWidgets import QTabWidget
from qtpy.QtCore import Signal

from supa.lib.py_tools.features.pymonk.view.body._abstract_asset_edit_widget \
    import _AbstractAssetEditWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    graph_node import GraphNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.new_graph.new_graphics_scene import \
    NewGraphicsScene
from supa.lib.py_tools.features.pymonk.view.body.tabs.new_graph.new_graphics_view import \
    NewGraphicsView
from supa.lib.py_tools.features.pymonk.view.body.tabs.picker.\
    anim_picker_tab_widget import AnimPickerTabWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.guides.guides_tab_widget\
    import GuidesTabWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.limbs.limbs_tab_widget\
    import LimbsTabWidget
from supa.lib.py_tools.qt.connectable_nodes import GraphWidget


class AssetEditWidget(_AbstractAssetEditWidget):
    """
    QWidget that includes several graph widgets gathered into a common
    QTabWidget
    - A LimbGraphWidget
    - A GuidesGraphWidget
    - An AnimPickerGraph (inherited)
    """
    tab_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.limbs_tab = LimbsTabWidget(parent=self)
        self.guides_tab = GuidesTabWidget(parent=self)
        self.picker_tab = AnimPickerTabWidget(parent=self)

        self.tabs = (self.limbs_tab,
                     self.guides_tab,
                     self.picker_tab
                     )

        # scene = NewGraphicsScene(parent=self)
        # scene.addText('New Scene')
        # view = NewGraphicsView(scene)
        # self.tabs = [view]

        # Tabs ----------------------------------------------------------------
        self.tab_widget = QTabWidget(parent=self)
        for tab in self.tabs:
            self.tab_widget.addTab(tab, tab.tab_label)

        self.tab_widget.currentChanged.connect(self.emit_graph_changed)

        # Set to False in order to disable Auto Refresh when changing tab
        # (need to implement the self._refresh state update manually if so).
        self._refresh = True

        self.layout().addWidget(self.tab_widget, 0, 1)

        # initialize
        self._current_tab = self.tabs[0]
        self._current_graph = self.current_tab.graph

    @property
    def current_tab(self):
        return self._current_tab

    @property
    def current_graph(self):
        return self._current_graph

    @property
    def limb_settings(self):
        return None
        # return self.limbs_tab.limb_settings_widget

    @property
    def custom_context_menu_requested(self):
        return self.limbs_tab.graph.custom_context_menu_requested

    @property
    def hovered_graph_nodes(self) -> List[GraphNode]:
        return self.asset_edit_widget.hovered_graph_nodes

    def emit_graph_changed(self, index):
        self._current_tab = self.tabs[index]
        self._current_graph = self.current_tab.graph
        self.tab_changed.emit()
