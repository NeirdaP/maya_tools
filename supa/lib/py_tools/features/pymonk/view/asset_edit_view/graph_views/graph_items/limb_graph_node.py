from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_items.graph_node import GraphNode


class LimbNode(GraphNode):
    def __init__(self, graph_widget, limb, *args, **kwargs):
        super(LimbNode, self).__init__(graph_widget, limb, *args, **kwargs)

    def mouseDoubleClickEvent(self, event):
        self.controller.set_limb_model_attributes(self)
