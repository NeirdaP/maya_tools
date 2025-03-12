from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.graph_edge import \
    Edge
from .abstract_graphics_view import AbstractGraphicsView


class GraphicsView(AbstractGraphicsView):

    def __init__(self, scene, asset_name=None, parent=None):
        super().__init__(scene, asset_name, parent=parent)
        self.setInteractive(True)

        self._edges = set()

    @property
    def edges(self):
        return self._edges

    def draw_edge(self, parent, child, color):
        edge = Edge(parent, child, color)
        parent_z_value = child.zValue()
        edge.setZValue(-1)
        self.edges.add(edge)

    def set_edges_display(self, state):
        edges = self.edges
        for edge in edges:
            edge.setVisible(state)
