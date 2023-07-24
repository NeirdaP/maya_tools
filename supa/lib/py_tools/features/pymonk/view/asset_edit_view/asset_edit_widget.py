from qtpy import QtWidgets

from smks_core.logging import LOGGER

from .graph_views.guides_graph_widget import GuidesGraphWidget
from .graph_views.limbs_graph_widget import LimbsGraphWidget
from .graph_views.picker_graph_widget import PickerGraphWidget


class AssetEditWidget(QtWidgets.QWidget):
    def __init__(self, *args, **kwargs):
        super(AssetEditWidget, self).__init__(*args, **kwargs)
        self._controller = None

        self._current_graph = None

        self.setEnabled(False)

        self.setLayout(QtWidgets.QGridLayout())

        self.layout().setContentsMargins(0, 0, 0, 0)

        # Graph Layout --------------------------------------------------------
        graph_layout = QtWidgets.QVBoxLayout()
        graph_layout.setContentsMargins(0, 0, 0, 0)
        self.limbs_graph = LimbsGraphWidget()
        self.guides_graph = GuidesGraphWidget()
        self.anim_picker_graph = PickerGraphWidget()
        self.graphs = (self.limbs_graph, self.guides_graph,
                       self.anim_picker_graph)

        # Set to False in order to disable Auto Refresh when changing tab
        # (need to implement the self._refresh state update manually if so).
        self._refresh = True

        # Tabs ----------------------------------------------------------------
        self.tab_widget = QtWidgets.QTabWidget()
        for graph in self.graphs:
            self.tab_widget.addTab(graph, graph.tab_label)

        graph_layout.addWidget(self.tab_widget)

        self.layout().addLayout(graph_layout, 0, 1)

    @property
    def controller(self):
        return self._controller

    @property
    def refresh(self):
        """
        Set to True to force the self.current_graph to re draw itself.
        :return: refresh desired state for the QGraphicsScene.
        :rtype: bool
        """
        return self._refresh

    @property
    def model(self):
        return self.controller.model

    @property
    def current_graph(self):
        return self._current_graph

    @property
    def hovered_graph_nodes(self):
        """
        Return the matching property from self.asset_structure_graph
        :return: list of LimbLoc instances associated with hovered graph nodes
        :rtype: list
        """
        return self.current_graph.hovered_graph_nodes

    @property
    def selected_graph_nodes(self):
        return self.current_graph.selected_graph_nodes

    def set_mode(self, index):
        self.controller.set_mode(index)

    def tab_changed(self, index):
        graph = self.graphs[index]
        if self.refresh:
            graph.initialize()
            self._current_graph = graph
            self.controller.draw_asset()
            # self.set_mode(index)  # TO FIX

    def set_controller(self, controller):
        self._controller = controller

        for graph in self.graphs:
            graph.set_controller(self.controller)

        self.limbs_graph.set_model(self.model.limbs)
        self.guides_graph.set_model(self.model.guides)
        self.anim_picker_graph.set_model(self.model.controllers)

        # self.tab_widget.currentChanged.connect(self.set_mode)
        self.tab_widget.currentChanged.connect(self.tab_changed)

        # make sure to specify the tab index manually to trigger the update of
        # the self.current_tab attribute.
        self.tab_changed(0)

    def initialize(self):
        self.setEnabled(True)
        for graph in self.graphs:
            graph.initialize()

    def fit_view(self):
        """
        Fit all graph widgets from self.graphs.
        """
        for graph in self.graphs:
            graph.fit_view()

    def set_current_limbs(self, selected_limbs, limbs_dict):
        self.limb_editor.set_current_limbs(selected_limbs, limbs_dict)
        self.selected_limbs_label.set_selected_limbs(selected_limbs)
