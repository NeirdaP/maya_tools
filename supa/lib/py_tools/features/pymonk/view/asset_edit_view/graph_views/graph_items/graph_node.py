from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items.custom_paint_graph_node import CustomPaintGraphNode


class GraphNode(CustomPaintGraphNode):
    """
    Class that represents a common QGraphicsItem node that should be uses in
    Pymonk QGraphicsScenes.
    Methods:
        - set_direction: to specify node's new graph direction (either x or y).
        - set_segments: specify the amount of segments the nod should display,
        affecting its width and height, based its direction.
    """
    def __init__(self, graph_widget, limb, *args, **kwargs):
        super(GraphNode, self).__init__(graph_widget, limb, *args, **kwargs)
