import weakref
import math
from smks_core.utils.python import logging_tools
from qtpy import QtWidgets, QtCore, QtGui


class Edge(QtWidgets.QGraphicsItem):
    Pi = math.pi
    TwoPi = 2.0 * Pi

    Type = QtWidgets.QGraphicsItem.UserType + 2

    def __init__(self, sourceNode, destNode):
        QtWidgets.QGraphicsItem.__init__(self)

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
        logger = LOGGER.getLogger('boundingRect')
        logger.setLevel(LOGGER.INFO)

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


class Node(QtWidgets.QGraphicsItem):
    Type = QtWidgets.QGraphicsItem.UserType + 1

    def __init__(self, graphWidget, label=None):
        QtWidgets.QGraphicsItem.__init__(self)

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

        self.graph = weakref.ref(graphWidget)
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
        if self.color != 'yellow':
            if color == 'green':
                self.color = QtCore.Qt.darkGreen
            elif color == 'blue':
                self.color = QtCore.Qt.darkBlue
            elif color == 'red':
                self.color = QtCore.Qt.darkRed
        # self.update(self.boundingRect())

    def set_segments(self, segments):
        self.segments = segments
        logger = LOGGER.getLogger('set_segments')
        logger.setLevel(LOGGER.INFO)
        logger.debug('segments are now: {}'.format(self.segments))
        self.update_center()

    def paint(self, painter, option, widget):
        logger = LOGGER.getLogger('paint')
        logger.setLevel(LOGGER.INFO)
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
        # if option.state & QtWidgets.QStyle.State_Sunken:
        #     color = QtGui.QColor(self.color).lighter(200)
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

    def itemChange(self, change, value):
        if change == QtWidgets.QGraphicsItem.ItemPositionChange:
            for edge in self.edgeList:
                edge().adjust()
            self.graph().itemMoved()

        return QtWidgets.QGraphicsItem.itemChange(self, change, value)

    def mousePressEvent(self, event):
        self.update()
        QtWidgets.QGraphicsItem.mousePressEvent(self, event)

    def mouseReleaseEvent(self, event):
        self.update()
        QtWidgets.QGraphicsItem.mouseReleaseEvent(self, event)


class GraphWidget(QtWidgets.QGraphicsView):
    def __init__(self):
        QtWidgets.QGraphicsView.__init__(self)

        self.timerId = 0
        self.nodes = []

        scene = QtWidgets.QGraphicsScene(self)
        scene.setItemIndexMethod(QtWidgets.QGraphicsScene.NoIndex)
        scene.setSceneRect(-200, -200, 400, 400)
        self.setScene(scene)
        self.setCacheMode(QtWidgets.QGraphicsView.CacheBackground)
        self.setRenderHint(QtGui.QPainter.Antialiasing)
        self.setTransformationAnchor(QtWidgets.QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QtWidgets.QGraphicsView.AnchorViewCenter)
        scene.selectionChanged.connect(self._scene_selection_changed)
        self.setDragMode(self.ScrollHandDrag)

        root_node = self.create_node(label='Root')
        spine_node = self.create_node(
            label='Anticonstitutionnellement', parent_node=root_node)
        neck_node = self.create_node(label='Neck', parent_node=spine_node)

        spine_node.set_segments(3)
        neck_node.set_segments(2)

        root_node.setPos(0, 0)
        spine_node.setPos(50, 40)
        neck_node.setPos(100, 80)

        root_node.set_node_color('green')
        spine_node.set_node_color('red')
        neck_node.set_node_color('blue')

        self.scale(0.8, 0.8)
        self.setMinimumSize(400, 400)
        self.setWindowTitle(self.tr("Automonk"))

    def _scene_selection_changed(self):
        logger = LOGGER.getLogger('_scene_selection_changed')
        selected_items = self.scene().selectedItems()
        logger.info('selected_items: {}'.format(selected_items))

    def create_node(self, label='New_node#', parent_node=None):
        node = Node(self, label=label)
        self.scene().addItem(node)
        if parent_node:
            self.scene().addItem(Edge(parent_node, node))
        self.nodes.append(node)
        return node

    def itemMoved(self):
        if not self.timerId:
            self.timerId = self.startTimer(1000 / 25)

    def keyPressEvent(self, event):
        key = event.key()

        if key == QtCore.Qt.Key_Up:
            self.centerNode.moveBy(0, -20)
        elif key == QtCore.Qt.Key_Down:
            self.centerNode.moveBy(0, 20)
        elif key == QtCore.Qt.Key_Left:
            self.centerNode.moveBy(-20, 0)
        elif key == QtCore.Qt.Key_Right:
            self.centerNode.moveBy(20, 0)
        elif key == QtCore.Qt.Key_Plus:
            self.scaleView(1.2)
        elif key == QtCore.Qt.Key_Minus:
            self.scaleView(1 / 1.2)
        elif key == QtCore.Qt.Key_Space or key == QtCore.Qt.Key_Enter:
            for item in self.scene().items():
                if isinstance(item, Node):
                    item.setPos(
                        -150 + QtCore.qrand() % 300,
                        -150 + QtCore.qrand() % 300)
        else:
            QtWidgets.QGraphicsView.keyPressEvent(self, event)

    def wheelEvent(self, event):
        self.scaleView(math.pow(2.0, event.delta() / 240.0))

    def drawBackground(self, painter, rect):
        # Shadow.
        sceneRect = self.sceneRect()

        # Text.
        textRect = QtCore.QRectF(
            sceneRect.left() + 4, sceneRect.top() + 4, sceneRect.width() - 4,
            sceneRect.height() - 4)
        message = self.tr("Supermoine")

        font = painter.font()
        font.setBold(True)
        font.setPointSize(14)
        painter.setFont(font)
        painter.setPen(QtCore.Qt.green)
        painter.drawText(textRect, message)

    def scaleView(self, scaleFactor):
        factor = self.matrix().scale(
            scaleFactor, scaleFactor).mapRect(
                QtCore.QRectF(0, 0, 1, 1)).width()

        if factor < 0.07 or factor > 100:
            return

        self.scale(scaleFactor, scaleFactor)


widget = GraphWidget()
widget.show()
