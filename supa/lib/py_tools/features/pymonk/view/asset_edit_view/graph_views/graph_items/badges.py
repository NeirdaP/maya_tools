from qtpy.QtWidgets import QGraphicsItem, QStyle
from qtpy.QtGui import QColor, QBrush, QPen, QFont, QTextOption, QPainter
from qtpy.QtCore import QRectF, QRect, Qt, QPointF

from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.settings.graph_settings import GraphSettings
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_items._abstract_graph_node import \
    AbstractGraphNode


class _AbstractBadge(AbstractGraphNode):

    def __init__(self, graph_widget, label=None, *args, **kwargs):
        super(_AbstractBadge, self).__init__(graph_widget, label=label,
                                             *args, **kwargs)
        self.margin = 1
        self.pen = QPen()
        # self.unit = GraphSettings.GRID_UNIT
        self.setFlag(self.ItemIsMovable, False)
        self.color = Qt.green
        self.corner_radii = (GraphSettings.CORNER_RADIUS // 2,
                             GraphSettings.CORNER_RADIUS // 2)
        self.unit = GraphSettings.GRID_UNIT // 2

    def _get_dimensions(self):
        """
        Return a couple of pixel values for both width and height.
        :return: return a tuple with (width, height)
        :rtype: (int, int)
        """
        unit = self.unit
        LOGGER.debug(f'unit: {unit}')
        width = unit
        height = unit
        LOGGER.debug(f'Returning dimensions: {width}, {height}')
        return width, height

    def _get_bounding_dimensions(self):
        """
        Return a couple of pixel values for both width and height.
        :return: return a tuple with (width, height)
        :rtype: (int, int)
        """
        width, height = self._get_dimensions()
        twice_pen = 2 * self.pen.width()
        return width + twice_pen, height + twice_pen

    def _get_bounding_center(self):
        """
        Get node's center coordinates based on its width and height.
        :return: tuple of x and y coordinates of the node's center.
        :rtype: (int, int)
        """
        width, height = self._get_bounding_dimensions()
        return width * -.5, height * -.5

    def boundingRect(self):
        # return QRectF(*self.get_center(), *self._get_dimensions())
        return QRect(*self._get_bounding_center(),
                     *self._get_bounding_dimensions())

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
        return super(_AbstractBadge, self).itemChange(change, value)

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
        LOGGER.debug(f'Painting {self.label}...')
        # self.pen = Qt.NoPen

        painter.setPen(self.pen)
        # painter.setBrush(Qt.darkGray)
        painter.setRenderHint(QPainter.Antialiasing)

        # Alternative Color when selected -------------------------------------
        if option.state & QStyle.State_Selected:
            color = QColor(self.color).lighter(200)
        else:
            color = QColor(self.color)
        LOGGER.debug(f'using color: {color}')
        painter.setBrush(QBrush(color))

        # Text ----------------------------------------------------------------
        # painter.setPen(QPen(Qt.black, 0))
        # painter.setPen(self.pen)
        font = QFont()
        font.setWeight(400)
        font.setPointSize(5)
        font.setBold(True)
        painter.setFont(font)

        # Paint main rounded rectangle
        center = self.get_center()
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


class FkBadge(_AbstractBadge):
    def __init__(self, *args, **kwargs):
        super(FkBadge, self).__init__(*args, **kwargs)
        self.color = Qt.blue


class IkBadge(_AbstractBadge):
    def __init__(self, *args, **kwargs):
        super(IkBadge, self).__init__(*args, **kwargs)
        self.color = Qt.cyan


class RibbonBadge(_AbstractBadge):
    def __init__(self, *args, **kwargs):
        super(RibbonBadge, self).__init__(*args, **kwargs)
        self.color = Qt.magenta


class IkSplineBadge(_AbstractBadge):
    def __init__(self, *args, **kwargs):
        super(IkSplineBadge, self).__init__(*args, **kwargs)
        self.color = Qt.darkCyan
