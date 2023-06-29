from abc import abstractmethod

from qtpy import QtGui, QtCore, QtWidgets
from qtpy.QtWidgets import QGraphicsView

from smks_core.logging import LOGGER

from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items.graph_node import Node
from .abstract_graph_widget import AbstractGraphWidget
from .maya_like_graph_widget import MayaLikeGraphWidget
from .pymonk_icon import PymonkIcon


class GraphWidget(AbstractGraphWidget):

    class Settings:
        GRID_SIZE = 10
        GRID_STEP = 10

    @staticmethod
    def get_q_color(color):
        color_dict = {'green': QtCore.Qt.darkGreen,
                      'blue': QtCore.Qt.darkCyan,
                      'red': '#a14107'}
        return color_dict.get(color, QtCore.Qt.darkYellow)

    def __init__(self, asset_name=None, *args, **kwargs):
        super(GraphWidget, self).__init__(asset_name, *args, **kwargs)

    def _draw_icon(self):
        self.scene().addItem(PymonkIcon())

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

    @staticmethod
    def set_node_position(node, position):
        """
        Place the given node at given position and update it's edges
        :param node: Node (QGraphicsItem)
        :type node: Node
        :param position: x, y position
        :type position: list, tuple
        """
        if not node:
            raise ValueError(f'Expected a node, got {node}')
        if not position:
            raise ValueError(f'Expected a position, got {position}')
        q_position = QtCore.QPointF(*position)
        node.setPos(q_position)
        node.update_edges()

    @abstractmethod
    def draw_limb(self, label, color, edge_color, parent_node=None):
        pass
