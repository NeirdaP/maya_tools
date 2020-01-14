import weakref
import logging
from qtpy import QtCore, QtGui, QtWidgets


class Node(QtWidgets.QGraphicsItem):
    Type = QtWidgets.QGraphicsItem.UserType + 1

    def __init__(self, graphWidget, label=None, *args, **kwargs):
        super(Node, self).__init__(*args, **kwargs)

        # Label
        self.label = 'New_node#'
        if label:
            self.label = label

        # Size
        self.node_width = 60
        self.node_height = 30
        self.update_center()

        # Color
        self.color = QtCore.Qt.yellow

        # Segments
        self.segments = 1

        # self.graph = weakref.ref(graphWidget)
        self.graph = graphWidget
        self.edgeList = []
        self.newPos = QtCore.QPointF()
        self.setFlag(QtWidgets.QGraphicsItem.ItemIsMovable)
        self.setFlag(QtWidgets.QGraphicsItem.ItemIsSelectable)
        self.setFlag(QtWidgets.QGraphicsItem.ItemSendsGeometryChanges)
        self.setCacheMode(self.DeviceCoordinateCache)
        self.setZValue(1)

    def update_center(self):
        self.center_x = self.node_width * -.5
        self.center_y = self.node_height * -.5

    def type(self):
        return Node.Type

    def addEdge(self, edge):
        self.edgeList.append(weakref.ref(edge))
        edge.adjust()

    def edges(self):
        return self.edgeList

    def boundingRect(self):
        return QtCore.QRectF(
            self.center_x,
            self.center_y,
            self.node_width,
            self.node_height * self.segments)

    # def shape(self):
    #     path = QtGui.QPainterPath()
    #     path.addEllipse(-10, -10, 20, 20)
    #     return path

    def set_node_color(self, color):
        logger = logging.getLogger('set_node_color')
        logger.setLevel(logging.DEBUG)

        self.color = self.graph.get_q_color(color)
        logger.debug('self.color: {}'.format(self.color))

    def set_segments(self, segments):
        self.segments = segments
        logger = logging.getLogger('set_segments')
        logger.setLevel(logging.INFO)
        logger.debug('segments are now: {}'.format(self.segments))
        self.update_center()

    def paint(self, painter, option, widget):
        logger = logging.getLogger('paint')
        logger.setLevel(logging.INFO)
        logger.debug('painting...')

        corner_radius_x = 10
        corner_radius_y = 10

        painter.setPen(QtCore.Qt.NoPen)
        painter.setBrush(QtCore.Qt.darkGray)
        painter.drawRoundedRect(
            self.node_width * -.5, self.node_height * -.5,
            self.node_width, self.node_height,
            corner_radius_x, corner_radius_y)

        # Alternative Color when selected -------------------------------------
        color = QtGui.QColor(self.color)
        logger.debug('using color: {}'.format(self.color))
        if option.state & QtWidgets.QStyle.State_Selected:
            color = QtGui.QColor(self.color).lighter(200)
        else:
            color = QtGui.QColor(self.color)
        painter.setBrush(QtGui.QBrush(color))

        # Text ----------------------------------------------------------------
        margin = 10
        text_option = QtGui.QTextOption()
        text_option.setAlignment(QtCore.Qt.AlignCenter)
        text_option.setWrapMode(QtGui.QTextOption.WrapAnywhere)
        label_rect = QtCore.QRectF(
            self.node_width * -.5 + margin, self.node_height * -.5 + margin,
            self.node_width - margin * 2,
            self.node_height * self.segments - margin * 2)
        painter.setPen(QtGui.QPen(QtCore.Qt.black, 0))
        painter.drawRoundedRect(
            self.center_x, self.center_y,
            self.node_width, self.node_height * self.segments,
            corner_radius_x, corner_radius_y)
        painter.drawText(label_rect, self.label, text_option)

        # Segments ------------------------------------------------------------
        if self.segments:
            point1 = QtCore.QPointF(
                self.node_width * -.5, self.node_height * 3)
            point2 = QtCore.QPointF(self.node_width * .5, self.node_height * 3)
            painter.setPen(QtGui.QPen(QtCore.Qt.black, 0))
            logger.debug('Drawing line at {}, {}'.format(point1, point2))
            painter.drawLine(point1, point2)

    def update_edges(self):
        for edge in self.edgeList:
            edge().adjust()

    def itemChange(self, change, value):
        logger = logging.getLogger('itemChange')
        logger.setLevel(logging.INFO)
        if change == QtWidgets.QGraphicsItem.ItemPositionChange:
            self.update_edges()

            # store position change
            limb_instance = self.graph.nodes.get(self)
            self.graph.nodes_position[limb_instance] = value
            logger.debug(
                'Position value for instance {} is now {}'.format(
                    limb_instance, value))

        return QtWidgets.QGraphicsItem.itemChange(self, change, value)

    def mousePressEvent(self, event):
        self.update()
        QtWidgets.QGraphicsItem.mousePressEvent(self, event)

    def mouseReleaseEvent(self, event):
        self.update()
        QtWidgets.QGraphicsItem.mouseReleaseEvent(self, event)
