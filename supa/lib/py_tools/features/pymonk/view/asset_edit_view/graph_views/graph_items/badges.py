from qtpy.QtWidgets import QGraphicsItem, QStyle
from qtpy.QtGui import QColor, QBrush, QPen, QFont, QTextOption
from qtpy.QtCore import QRectF, Qt, QPointF

from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.settings.graph_settings import GraphSettings
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_items._abstract_graph_node import \
    AbstractGraphNode


class _AbstractBadge(AbstractGraphNode):

    def __init__(self, graph_widget, label=None, *args, **kwargs):
        super(_AbstractBadge, self).__init__(graph_widget, label=label,
                                             *args, **kwargs)
        self.margin = 1
        # self.unit = GraphSettings.GRID_UNIT
        self.setFlag(self.ItemIsMovable, False)
        self.color = Qt.green
        self.corner_radii = (GraphSettings.CORNER_RADIUS // 2,
                             GraphSettings.CORNER_RADIUS // 2)
        self.outline_width = 2
        self.unit = GraphSettings.GRID_UNIT // 2

    def _get_dimensions(self):
        """
        Return a couple of pixel values for both width and height.
        :return: return a tuple with (width, height)
        :rtype: (int, int)
        """
        unit = self.unit
        outline_twice = self.outline_width * 2
        LOGGER.debug(f'outline_twice: {outline_twice}')
        LOGGER.debug(f'unit: {unit}')
        width = unit + outline_twice
        height = unit + outline_twice
        LOGGER.debug(f'Returning dimensions: {width}, {height}')
        return width, height

    def boundingRect(self):
        return QRectF(*self.get_center(), *self._get_dimensions())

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
        LOGGER.debug(f'Using self.margin: {self.margin}')
        return [_ + self.margin for _ in self.get_center()]

    def _get_label_dimensions(self):
        return self._get_label_width(), self._get_label_height()

    def paint(self, painter, option, widget):
        LOGGER.debug(f'Painting {self.label}...')
        painter.setPen(Qt.NoPen)
        painter.setBrush(Qt.darkGray)

        # Alternative Color when selected -------------------------------------
        if option.state & QStyle.State_Selected:
            color = QColor(self.color).lighter(200)
        else:
            color = QColor(self.color)
        LOGGER.debug(f'using color: {color}')
        painter.setBrush(QBrush(color))

        # Text ----------------------------------------------------------------
        painter.setPen(QPen(Qt.black, 0))
        font = QFont()
        font.setWeight(1000)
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

        # splits = self.get_splits()
        # if not splits:
        #     return
        # # Draw split lines across the node to represent the limb's segments.
        # splits_line_color = QColor(Qt.black)
        # splits_line_color.setAlpha(128)
        # for p1, p2 in splits:
        #     painter.setPen(QPen(splits_line_color, 0))
        #     painter.drawLine(QPointF(*p1), QPointF(*p2))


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
