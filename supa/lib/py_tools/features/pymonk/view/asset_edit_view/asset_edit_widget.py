from qtpy import QtWidgets
from .graph_views.graph_widget import GraphWidget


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
        self.asset_structure_graph = GraphWidget()
        self.guides_graph = GraphWidget()
        self.anim_picker_graph = GraphWidget()

        settings = (
            (self.asset_structure_graph, 'asset_structure'),
            (self.guides_graph, 'guides'),
            (self.anim_picker_graph, 'picker')
        )
        tab_widget = QtWidgets.QTabWidget()
        for widget, label in settings:
            tab_widget.addTab(widget, label)
        graph_layout.addWidget(tab_widget)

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
        return self.asset_structure_graph.hovered_graph_nodes

    @property
    def selected_graph_nodes(self):
        return self.asset_structure_graph.selected_graph_nodes

    def set_node_position(self, *args, **kwargs):
        self.asset_structure_graph.set_node_position(*args, **kwargs)

    def set_controller(self, controller):
        self._controller = controller

        self.asset_structure_graph.set_controller(self.controller)
        self.guides_graph.set_controller(self.controller)
        self.anim_picker_graph.set_controller(self.controller)

        self.asset_structure_graph.set_model(self.model.limbs)
        self.guides_graph.set_model(self.model.guides)
        self.anim_picker_graph.set_model(self.model.controllers)

    def draw_limb_in_asset_structure_graph(self, *args, **kwargs):
        return self.asset_structure_graph.draw_limb(*args, **kwargs)

    def draw_limb_in_guides_graph(self, *args, **kwargs):
        return self.guides_graph.draw_limb(*args, **kwargs)

    def update(self):
        self.setEnabled(True)
        self.asset_structure_graph.update()
        self.guides_graph.update()

    def set_current_limbs(self, selected_limbs, limbs_dict):
        self.limb_editor.set_current_limbs(selected_limbs, limbs_dict)
        self.selected_limbs_label.set_selected_limbs(selected_limbs)
