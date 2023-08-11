from qtpy.QtGui import QBrush
from qtpy.QtCore import Qt

from smks_core.logging import LOGGER

from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.\
    graph_node import GraphNode


class LimbNode(GraphNode):
    def __init__(self, graph_widget, limb, *args, **kwargs):
        super().__init__(graph_widget, limb, *args, **kwargs)

    def mouseDoubleClickEvent(self, event):
        self.controller.set_limb_model_attributes(self)


class PycoeurLimbNode(LimbNode):
    def __init__(self, graph_widget, limb, *args, **kwargs):
        super().__init__(graph_widget, limb, *args, **kwargs)
        # self.brush = QBrush(Qt.NoBrush)
        self._alpha = 50

    def mouseDoubleClickEvent(self, event):
        # QGraphicsItem.mouseDoubleClickEvent(event)
        LOGGER.info('doing nothing')
        pass
