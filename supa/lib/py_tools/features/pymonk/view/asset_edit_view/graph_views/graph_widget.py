from abc import abstractmethod

from qtpy import QtGui, QtCore, QtWidgets

from smks_core.logging import LOGGER, Indent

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

    # @staticmethod
    # def _get_valid_position(limb, parent_node):
    #     """
    # DEPRECATED
    #     Return a valid_position relative position in case position is (0, 0)
    #     :param limb:
    #     :type limb: MayaLimb
    #     :param parent_node:
    #     :type parent_node: QGraphicsItem
    #     :return: 2D coordinates
    #     :rtype: (int, int)
    #     """
    #     ind = Indent(0)
    #     position = limb.graph_position
    #     if position == (0, 0):
    #         relative_offset = limb.graph_offset
    #         LOGGER.debug(f"{ind.nt(1)}relative_offset: '{relative_offset}'")
    #
    #         # Get absolute position
    #         if parent_node:
    #             x_offset, y_offset = relative_offset
    #             position = (parent_node.pos().x() + x_offset,
    #                         parent_node.pos().y() + y_offset)
    #         else:
    #             position = relative_offset
    #         LOGGER.debug(f"{ind.nt(1)}position: '{position}'")
    #     return position

    @abstractmethod
    def draw_limb(self, limb_model, limb, edge_color, parent_node=None):
        pass
