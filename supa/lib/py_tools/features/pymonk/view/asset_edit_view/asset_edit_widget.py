from qtpy import QtWidgets
from .graph_views.graph_widget import GraphWidget
from .graph_views.guides_graph_widget import GuidesGraphWidget
from .graph_views.limbs_graph_widget import LimbsGraphWidget
from .graph_views.picker_graph_widget import PickerGraphWidget


class AssetEditWidget(QtWidgets.QWidget):
    def __init__(self, *args, **kwargs):
        super(AssetEditWidget, self).__init__(*args, **kwargs)
        self._controller = None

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
        self.tab_widget = QtWidgets.QTabWidget()
        self.tab_widget.addTab(self.limbs_graph, 'Limbs')
        self.tab_widget.addTab(self.guides_graph, 'Guides')
        self.tab_widget.addTab(self.anim_picker_graph, 'Picker')

        graph_layout.addWidget(self.tab_widget)

        self.layout().addLayout(graph_layout, 0, 1)

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    @property
    def hovered_graph_nodes(self):
        """
        Return the matching property from self.asset_structure_graph
        :return: list of LimbLoc instances associated with hovered graph nodes
        :rtype: list
        """
        return self.limbs_graph.hovered_graph_nodes

    @property
    def selected_graph_nodes(self):
        return self.limbs_graph.selected_graph_nodes

    def set_mode(self, index):
        self.controller.set_mode(index)

    def set_node_position(self, *args, **kwargs):
        self.limbs_graph.set_node_position(*args, **kwargs)

    def set_controller(self, controller):
        self._controller = controller

        self.limbs_graph.set_controller(self.controller)
        self.guides_graph.set_controller(self.controller)
        self.anim_picker_graph.set_controller(self.controller)

        self.limbs_graph.set_model(self.model.limbs)
        self.guides_graph.set_model(self.model.guides)
        self.anim_picker_graph.set_model(self.model.controllers)

        self.tab_widget.currentChanged.connect(self.set_mode)

    # def draw_limb_in_asset_structure_graph(self, *args, **kwargs):
    #     return self.limbs_graph.draw_limb(*args, **kwargs)
    #
    # def draw_limb_in_guides_graph(self, *args, **kwargs):
    #     return self.guides_graph.draw_limb(*args, **kwargs)
    #
    # def draw_limb_in_picker_graph(self, *args, **kwargs):
    #     return self.anim_picker_graph.draw_limb(*args, **kwargs)

    def draw_guides_in_guides_graph(self, *args, **kwargs):
        return self.guides_graph.draw_guides(*args, **kwargs)

    def draw_controllers_in_picker_graph(self, *args, **kwargs):
        return self.anim_picker_graph.draw_controllers(*args, **kwargs)

    def initialize(self):
        self.setEnabled(True)
        self.limbs_graph.initialize()
        self.guides_graph.initialize()

    def fit_view(self):
        """
        Fit all graph widgets from self.graphs.
        """
        for graph in self.graphs:
            graph.fit_view()

    def set_current_limbs(self, selected_limbs, limbs_dict):
        self.limb_editor.set_current_limbs(selected_limbs, limbs_dict)
        self.selected_limbs_label.set_selected_limbs(selected_limbs)
