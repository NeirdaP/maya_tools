import weakref
import math
from smks_core.logging import LOGGER
from qtpy import QtCore, QtGui, QtWidgets

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum

from smks_core.utils.python.math_tools import PI


class Edge(QtWidgets.QGraphicsItem):
    Type = QtWidgets.QGraphicsItem.UserType + 2

    def __init__(self, source_node, destination_node, color, *args, **kwargs):
        """
        
        :param source_node: 
        :type source_node: 
        :param destination_node: 
        :type destination_node: 
        :param color: edge color name
        :type color: str
        :param args: 
        :type args: list, tuple
        :param kwargs: 
        :type kwargs: dict
        """
        super(Edge, self).__init__(*args, **kwargs)

        self.arrowSize = 8.0
        self.sourcePoint = QtCore.QPointF()
        self.destination_point = QtCore.QPointF()
        self.setAcceptedMouseButtons(QtCore.Qt.NoButton)
        self.source = weakref.ref(source_node)
        self.destination = weakref.ref(destination_node)
        self._color_name = color
        self.source().add_edge(self)
        self.destination().add_edge(self)
        self.adjust()

    @property
    def pen_color(self):
        if self._color_name == PymonkEnum.YELLOW:
            return QtCore.Qt.yellow
        return QtCore.Qt.lightGray

    @property
    def brush_color(self):
        if self._color_name == PymonkEnum.YELLOW:
            return QtCore.Qt.darkYellow
        return QtCore.Qt.darkGray

    def type(self):
        return Edge.Type

    def sourceNode(self):
        return self.source()

    def set_source_node(self, node):
        self.source = weakref.ref(node)
        self.adjust()

    def dest_node(self):
        return self.destination()

    def set_destination_node(self, node):
        self.destination = weakref.ref(node)
        self.adjust()

    def adjust(self):
        if not self.source() or not self.destination():
            return
        LOGGER.debug('self.source(): {}'.format(self.source()))
        LOGGER.debug('self.dest(): {}'.format(self.destination()))

        line = QtCore.QLineF(
            self.mapFromItem(self.source(), 0, 0),
            self.mapFromItem(self.destination(), 0, 0))
        length = line.length()

        if length == 0.0:
            return

        # edgeOffset = QtCore.QPointF(
        #     (line.dx() * 10) / length, (line.dy() * 10) / length)
        edgeOffset = QtCore.QPointF(0, 0)

        self.prepareGeometryChange()
        self.sourcePoint = line.p1() + edgeOffset
        self.destination_point = line.p2() - edgeOffset

    def boundingRect(self):
        if not self.source() or not self.destination():
            return QtCore.QRectF()

        LOGGER.debug('self.sourcePoint: {}'.format(self.sourcePoint))
        LOGGER.debug('self.destPoint: {}'.format(self.destination_point))

        size = QtCore.QSizeF(
            self.destination_point.x() - self.sourcePoint.x(),
            self.destination_point.y() - self.sourcePoint.y())
        LOGGER.debug('size: {}'.format(size))

        rect = QtCore.QRectF(self.sourcePoint, size)

        output_rect = rect.normalized().adjusted(
            -self.arrowSize, -self.arrowSize, self.arrowSize, self.arrowSize)
        LOGGER.debug('output_rect: {}'.format(output_rect))

        return output_rect

    def paint(self, painter, option, widget):
        if not self.source() or not self.destination():
            return

        # add_source_arrow = False
        add_dest_arrow = True
        # Draw the line itself.
        line = QtCore.QLineF(self.sourcePoint, self.destination_point)

        if line.length() == 0.0:
            return

        pen_width = 1
        painter.setPen(
            QtGui.QPen(
                self.pen_color, pen_width, QtCore.Qt.SolidLine,
                QtCore.Qt.RoundCap, QtCore.Qt.RoundJoin))
        painter.drawLine(line)

        # Draw the arrows if there's enough room.
        angle = math.acos(line.dx() / line.length())
        if line.dy() >= 0:
            angle = (2 * PI) - angle

        painter.setBrush(self.brush_color)
        # if add_source_arrow:
        #     sourceArrowP1 = self.sourcePoint + QtCore.QPointF(
        #         math.sin(angle + PI / 3) * self.arrowSize,
        #         math.cos(angle + PI / 3) * self.arrowSize)
        #     sourceArrowP2 = self.sourcePoint + QtCore.QPointF(
        #         math.sin(angle + PI - PI / 3) * self.arrowSize,
        #         math.cos(angle + PI - PI / 3) * self.arrowSize)
        #     painter.drawPolygon(
        #         QtGui.QPolygonF([line.p1(), sourceArrowP1, sourceArrowP2]))

        size = self.arrowSize
        if add_dest_arrow:
            point1 = self.sourcePoint + QtCore.QPointF(
                math.sin(angle - PI / 3) * size,
                math.cos(angle - PI / 3) * size)
            point2 = self.sourcePoint + QtCore.QPointF(
                math.sin(angle - PI + PI / 3) * size,
                math.cos(angle - PI + PI / 3) * size)
            painter.drawPolygon(QtGui.QPolygonF([line.p2(), point1, point2]))
