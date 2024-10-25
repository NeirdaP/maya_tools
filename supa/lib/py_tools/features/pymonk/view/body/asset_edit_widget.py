from qtpy.QtWidgets import QTabWidget

from smks_core.logging import LOGGER
from supa.lib.py_tools.features.pymonk.view.body._abstract_asset_edit_widget \
    import _AbstractAssetEditWidget
from supa.lib.py_tools.features.pymonk.view.body.graph_views.\
    guides_graph_widget import GuidesGraphWidget
from supa.lib.py_tools.features.pymonk.view.body.graph_views.\
    limbs_graph_widget import LimbsGraphWidget


class AssetEditWidget(_AbstractAssetEditWidget):
    """
    QWidget that includes several graph widgets gathered into a common
    QTabWidget
    - A LimbGraphWidget
    - A GuidesGraphWidget
    - An AnimPickerGraph (inherited)
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.limbs_graph = LimbsGraphWidget()
        self.guides_graph = GuidesGraphWidget()
        self.graphs = (self.limbs_graph, self.guides_graph,
                       self.anim_picker_graph)

        # Tabs ----------------------------------------------------------------
        self.tab_widget = QTabWidget()
        for graph in self.graphs:
            self.tab_widget.addTab(graph, graph.tab_label)

        # Set to False in order to disable Auto Refresh when changing tab
        # (need to implement the self._refresh state update manually if so).
        self._refresh = True

        self.layout().addWidget(self.tab_widget, 0, 1)

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        super().set_controller(controller)

        self.limbs_graph.set_model(self.model.limbs)
        self.guides_graph.set_model(self.model.guides)
        self.anim_picker_graph.set_model(self.model.controllers)

        self.tab_changed(0)
        self.tab_widget.currentChanged.connect(self.tab_changed)
