from abc import abstractmethod

from qtpy import QtGui, QtCore, QtWidgets

from smks_core.logging import LOGGER

from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items.graph_node import Node
from .abstract_graph_widget import AbstractGraphWidget
from .maya_like_graph_widget import MayaLikeGraphWidget


class GraphWidget(AbstractGraphWidget):

    def __init__(self, asset_name=None, *args, **kwargs):
        super(GraphWidget, self).__init__(asset_name, *args, **kwargs)

    def drawBackground(self, painter, rect):
        LOGGER.debug('drawBackground')

        # Text.
        text_rect = QtCore.QRectF(
            self.sceneRect().left() + 4,
            self.sceneRect().top() + 4,
            self.sceneRect().width() - 4,
            self.sceneRect().height() - 4)
        message = self.tr(self.asset_name)

        font = painter.font()
        font.setBold(True)
        font.setPointSize(14)
        painter.setFont(font)
        painter.setPen(QtCore.Qt.green)
        painter.drawText(text_rect, message)

    @abstractmethod
    def draw_limb(self, label, color, edge_color, parent_node=None):
        pass
