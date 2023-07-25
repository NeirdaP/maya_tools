from qtpy.QtWidgets import QGraphicsItem, QStyle
from qtpy.QtGui import QColor, QBrush, QFont, QTextOption, QPainter
from qtpy.QtCore import QRectF, Qt

from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.settings.graph_settings import GraphSettings

from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items._abstract_graph_node import _AbstractGraphNode


class _AbstractGraphNodeSubPart(_AbstractGraphNode):

    def __init__(self, graph_widget, limb, color=Qt.green, *args, **kwargs):
        super(_AbstractGraphNodeSubPart, self).__init__(graph_widget, limb,
                                                        color, *args, **kwargs)
        self.margin = 1
        self.brush = QBrush(Qt.NoBrush)
        self.setFlag(QGraphicsItem.ItemIsMovable, False)
        self.setFlag(QGraphicsItem.ItemSendsGeometryChanges, False)
        self.corner_radii = (GraphSettings.CORNER_RADIUS // 2,
                             GraphSettings.CORNER_RADIUS // 2)
        self.unit = GraphSettings.GRID_UNIT // 2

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
        LOGGER.debug(f'change: {change}')
        LOGGER.debug(f'value: {value}')
        return super(_AbstractGraphNodeSubPart, self).itemChange(change, value)

    def _get_label_width(self):
        """
        Return a smaller width equal to: width - (2 * margin)
        :return: width subtracted by twice the margin value
        :rtype: int
        """
        LOGGER.debug(f'Using self.margin: {self.margin}')
        label_width = self.get_width() - (self.margin * 2)
        LOGGER.debug(f'label_width: {label_width}')
        return label_width

    def _get_label_height(self):
        """
        Return a smaller width equal to: height - (2 * margin)
        :return: height subtracted by twice the margin value
        :rtype: int
        """
        LOGGER.debug(f'Using self.margin: {self.margin}')
        label_height = self.get_height() - (self.margin * 2)
        LOGGER.debug(f'label_height: {label_height}')
        return label_height

    def _get_label_center(self):
        width, height = self._get_label_dimensions()
        return width * -.5, height * -.5

    def _get_label_dimensions(self):
        return self._get_label_width(), self._get_label_height()

    def paint(self, painter, option, widget):

        # Alternative Color when selected -------------------------------------
        if option.state & QStyle.State_Selected:
            color = QColor(self.color).lighter(200)
        else:
            color = QColor(self.color)
        self.brush.setColor(color)

        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(self.pen)
        painter.setBrush(self.brush)

        # Text ----------------------------------------------------------------
        # painter.setPen(QPen(Qt.black, 0))
        # painter.setPen(self.pen)
        font = QFont()
        font.setWeight(400)
        font.setPointSize(5)
        font.setBold(True)
        painter.setFont(font)

        # Paint main rounded rectangle
        center = self._get_center()
        LOGGER.debug(f'center: {center}')
        dimensions = self._get_dimensions()
        LOGGER.debug(f'dimensions: {dimensions}')
        corner_radii = self.corner_radii
        LOGGER.debug(f'corner_radii: {corner_radii}')
        painter.drawRoundedRect(*center, *dimensions, *corner_radii)

        LOGGER.debug('')

        # Paint Label Text
        label_rect = QRectF(*self._get_label_center(),
                            *self._get_label_dimensions())
        # label_rect = QRectF(*self._get_center(),
        #                     *self._get_dimensions())
        text_option = QTextOption()
        text_option.setAlignment(Qt.AlignCenter)
        text_option.setWrapMode(QTextOption.WrapAnywhere)
        painter.drawText(label_rect, self.label, text_option)


class _AbstractBadge(_AbstractGraphNodeSubPart):

    def __init__(self, graph_widget, limb, color=Qt.green, *args, **kwargs):
        super(_AbstractBadge, self).__init__(graph_widget, limb, color, *args,
                                             **kwargs)
        self.pen.setStyle(Qt.DotLine)

        # self.setFocusPolicy(Qt.NoFocus)
        self.setAcceptedMouseButtons(Qt.NoButton)
        self.setFlag(QGraphicsItem.ItemIsSelectable, False)
        self.setFlag(QGraphicsItem.ItemIsFocusable, False)
        # item->setFlag(QGraphicsItem::ItemFlag::NoMousePropagation);


class _AbstractAnim(_AbstractGraphNodeSubPart):

    def __init__(self, graph_widget, limb, color=Qt.green, *args, **kwargs):
        super(_AbstractAnim, self).__init__(graph_widget, limb, color, *args,
                                            **kwargs)
        self.pen.setStyle(Qt.SolidLine)
        self.color = Qt.darkGray
