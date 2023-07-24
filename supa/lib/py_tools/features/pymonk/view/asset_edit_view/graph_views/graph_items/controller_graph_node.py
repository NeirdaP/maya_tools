from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_items.graph_node import GraphNode


class ControllerNode(GraphNode):
    def __init__(self, graph_widget, limb, *args, **kwargs):
        super(ControllerNode, self).__init__(graph_widget, limb, *args,
                                             **kwargs)
