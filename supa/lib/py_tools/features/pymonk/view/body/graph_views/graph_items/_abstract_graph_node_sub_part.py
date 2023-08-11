from qtpy.QtWidgets import QGraphicsItem, QStyle
from qtpy.QtGui import QColor, QBrush, QFont, QTextOption
from qtpy.QtCore import QRectF, Qt

from smks_core.rigging.pymonk.settings.graph_settings import GraphSettings

from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.\
    _abstract_graph_node import _AbstractGraphNode


class _AbstractGraphNodeSubPart(_AbstractGraphNode):

    def __init__(self, graph_widget, limb, color=Qt.green, *args, **kwargs):
        super(_AbstractGraphNodeSubPart, self).__init__(graph_widget, limb,
                                                        color, *args, **kwargs)
        self.margin = 1
        self.setFlag(QGraphicsItem.ItemIsMovable, False)
        self.setFlag(QGraphicsItem.ItemSendsGeometryChanges, False)
        self.corner_radii = (GraphSettings.CORNER_RADIUS // 2,
                             GraphSettings.CORNER_RADIUS // 2)
        self.unit = GraphSettings.GRID_UNIT // 2

    @property
    def text_option(self):
        text_option = QTextOption()
        text_option.setAlignment(Qt.AlignCenter)
        text_option.setWrapMode(QTextOption.WrapAnywhere)
        return text_option

    def itemChange(self, change, value):
        """
        Subclassing of built function that watches any change on Graph items.
        If an item position change occurs, update the edges linking the nodes
        together.
        :param change: type of change
        :type change:
        :param value:
        :type value:
        :return: inherited return value from mother class.itemChange method
        :rtype: Unknown
        """
        return super(_AbstractGraphNodeSubPart, self).itemChange(change, value)

    def _get_label_width(self):
        """
        Return a smaller width equal to: width - (2 * margin)
        :return: width subtracted by twice the margin value
        :rtype: int
        """
        label_width = self.get_width() - (self.margin * 2)
        return label_width

    def _get_label_height(self):
        """
        Return a smaller width equal to: height - (2 * margin)
        :return: height subtracted by twice the margin value
        :rtype: int
        """
        label_height = self.get_height() - (self.margin * 2)
        return label_height

    def _get_label_center(self):
        width, height = self._get_label_dimensions()
        return width * -.5, height * -.5

    def _get_label_dimensions(self):
        return self._get_label_width(), self._get_label_height()
