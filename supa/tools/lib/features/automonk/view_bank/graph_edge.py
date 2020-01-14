import weakref
import math
import logging
from qtpy import QtCore, QtGui, QtWidgets


class Edge(QtWidgets.QGraphicsItem):
    Pi = math.pi
    TwoPi = 2.0 * Pi

    Type = QtWidgets.QGraphicsItem.UserType + 2

    def __init__(self, sourceNode, destNode, *args, **kwargs):
        super(Edge, self).__init__(*args, **kwargs)

        self.arrowSize = 8.0
        self.sourcePoint = QtCore.QPointF()
        self.destPoint = QtCore.QPointF()
        self.setAcceptedMouseButtons(QtCore.Qt.NoButton)
        self.source = weakref.ref(sourceNode)
        self.dest = weakref.ref(destNode)
        self.source().addEdge(self)
        self.dest().addEdge(self)
        self.adjust()

    def type(self):
        return Edge.Type

    def sourceNode(self):
        return self.source()

    def setSourceNode(self, node):
        self.source = weakref.ref(node)
        self.adjust()

    def destNode(self):
        return self.dest()

    def setDestNode(self, node):
        self.dest = weakref.ref(node)
        self.adjust()

    def adjust(self):
        if not self.source() or not self.dest():
            return
        logger = logging.getLogger('adjust')
        logger.setLevel(logging.INFO)
        logger.debug('self.source(): {}'.format(self.source()))
        logger.debug('self.dest(): {}'.format(self.dest()))

        line = QtCore.QLineF(
            self.mapFromItem(self.source(), 0, 0),
            self.mapFromItem(self.dest(), 0, 0))
        length = line.length()

        if length == 0.0:
            return

        # edgeOffset = QtCore.QPointF(
        #     (line.dx() * 10) / length, (line.dy() * 10) / length)
        edgeOffset = QtCore.QPointF(0, 0)

        self.prepareGeometryChange()
        self.sourcePoint = line.p1() + edgeOffset
        self.destPoint = line.p2() - edgeOffset

    def boundingRect(self):
        logger = logging.getLogger('boundingRect')
        logger.setLevel(logging.INFO)

        if not self.source() or not self.dest():
            return QtCore.QRectF()

        logger.debug('self.sourcePoint: {}'.format(self.sourcePoint))
        logger.debug('self.destPoint: {}'.format(self.destPoint))

        size = QtCore.QSizeF(
            self.destPoint.x() - self.sourcePoint.x(),
            self.destPoint.y() - self.sourcePoint.y())
        logger.debug('size: {}'.format(size))

        rect = QtCore.QRectF(self.sourcePoint, size)

        output_rect = rect.normalized().adjusted(
            -self.arrowSize, -self.arrowSize, self.arrowSize, self.arrowSize)
        logger.debug('output_rect: {}'.format(output_rect))

        return output_rect

    def paint(self, painter, option, widget):
        if not self.source() or not self.dest():
            return

        add_source_arrow = False
        add_dest_arrow = True
        # Draw the line itself.
        line = QtCore.QLineF(self.sourcePoint, self.destPoint)

        if line.length() == 0.0:
            return

        penWidth = 1
        painter.setPen(
            QtGui.QPen(
                QtCore.Qt.lightGray, penWidth, QtCore.Qt.SolidLine,
                QtCore.Qt.RoundCap, QtCore.Qt.RoundJoin))
        painter.drawLine(line)

        # Draw the arrows if there's enough room.
        angle = math.acos(line.dx() / line.length())
        if line.dy() >= 0:
            angle = Edge.TwoPi - angle

        painter.setBrush(QtCore.Qt.darkGray)
        if add_source_arrow:
            sourceArrowP1 = self.sourcePoint + QtCore.QPointF(
                math.sin(angle + Edge.Pi / 3) * self.arrowSize,
                math.cos(angle + Edge.Pi / 3) * self.arrowSize)
            sourceArrowP2 = self.sourcePoint + QtCore.QPointF(
                math.sin(angle + Edge.Pi - Edge.Pi / 3) * self.arrowSize,
                math.cos(angle + Edge.Pi - Edge.Pi / 3) * self.arrowSize)
            painter.drawPolygon(
                QtGui.QPolygonF([line.p1(), sourceArrowP1, sourceArrowP2]))

        if add_dest_arrow:
            destArrowP1 = self.sourcePoint + QtCore.QPointF(
                math.sin(angle - Edge.Pi / 3) * self.arrowSize,
                math.cos(angle - Edge.Pi / 3) * self.arrowSize)
            destArrowP2 = self.sourcePoint + QtCore.QPointF(
                math.sin(angle - Edge.Pi + Edge.Pi / 3) * self.arrowSize,
                math.cos(angle - Edge.Pi + Edge.Pi / 3) * self.arrowSize)
            painter.drawPolygon(
                QtGui.QPolygonF([line.p2(), destArrowP1, destArrowP2]))
