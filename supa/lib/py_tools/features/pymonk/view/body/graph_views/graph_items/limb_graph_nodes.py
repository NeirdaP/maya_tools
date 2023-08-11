from qtpy.QtGui import QColor

from smks_core.logging import LOGGER

from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.\
    graph_node import GraphNode


class LimbNode(GraphNode):
    def __init__(self, graph_widget, limb, *args, **kwargs):
        super().__init__(graph_widget, limb, *args, **kwargs)

    def mouseDoubleClickEvent(self, event):
        self.controller.set_limb_model_attributes(self)
        
    def paint(self, painter, option, widget):
        super().paint(painter, option, widget)


class PycoeurLimbNode(LimbNode):
    def __init__(self, graph_widget, limb, *args, **kwargs):
        super().__init__(graph_widget, limb, *args, **kwargs)
        self._alpha = 0

    @property
    def alpha(self):
        return self._alpha

    @property
    def outline_color(self):
        # return QColor(Qt.black)
        return QColor(self._color)

    @property
    def fill_color(self):
        color = QColor(self._color)
        color.setAlpha(self.alpha)
        return color

    def mouseDoubleClickEvent(self, event):
        # QGraphicsItem.mouseDoubleClickEvent(event)
        LOGGER.info('doing nothing')
        pass
