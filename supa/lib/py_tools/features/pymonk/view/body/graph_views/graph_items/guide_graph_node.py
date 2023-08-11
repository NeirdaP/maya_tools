from qtpy.QtCore import Qt

from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.graph_node import GraphNode


class GuideNode(GraphNode):
    def __init__(self, graph_widget, limb, *args, **kwargs):
        super(GuideNode, self).__init__(graph_widget, limb, *args, **kwargs)
        self._color = Qt.magenta
