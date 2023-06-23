from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_items.graph_node import Node


class ControllerNode(Node):
    def __init__(self, graph_widget, label=None, *args, **kwargs):
        super(ControllerNode, self).__init__(graph_widget, label=label,
                                             *args, **kwargs)
