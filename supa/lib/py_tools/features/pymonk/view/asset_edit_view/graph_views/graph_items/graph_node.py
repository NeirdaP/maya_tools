import weakref
from smks_core.logging import LOGGER
from qtpy import QtCore, QtGui, QtWidgets

from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_settings import \
    GraphSettings
from supa.lib.py_tools.qt import smart_widgets as sw


class Node(sw.SortableGraphicsItem):
    """
    Typical Graph Node used in Pymonk Graph view. Can have Edges linking
    toward children nodes
    """
    Type = QtWidgets.QGraphicsItem.UserType + 1

    def __init__(self, graph_widget, label=None, *args, **kwargs):
        super(Node, self).__init__(*args, **kwargs)
        self._controller = None
        self._model = None

        # Label
        self._label = label if label else 'new_node#'

        # Size
        self.node_width = GraphSettings.GRID_UNIT
        self.node_height = GraphSettings.GRID_UNIT
        self.center_x = 0
        self.center_y = 0

        self.update_center()

        # Color
        self.color = QtCore.Qt.yellow

        # Segments
        self.segments = 1

        # self.graph = weakref.ref(graphWidget)
        self.graph = graph_widget
        self.edgeList = []
        self.newPos = QtCore.QPointF()
        self.setFlag(QtWidgets.QGraphicsItem.ItemIsMovable)
        self.setFlag(QtWidgets.QGraphicsItem.ItemIsSelectable)
        self.setFlag(QtWidgets.QGraphicsItem.ItemSendsGeometryChanges)
        self.setCacheMode(self.DeviceCoordinateCache)
        self.setZValue(1)
        self.setAcceptHoverEvents(True)

    @property
    def label(self):
        return self._label.capitalize()

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self._model

    def get_draw_x_position(self):
        return self.node_width * -.5

    def get_draw_y_position(self):
        return self.node_height * -.5

    def get_draw_label_x_position(self):
        return self.node_width * -.5 + GraphSettings.MARGIN

    def get_draw_label_y_position(self):
        return self.node_height * -.5 + GraphSettings.MARGIN

    def set_controller(self, controller):
        self._controller = controller

    def set_model(self, model):
        self._model = model

    def update_center(self):
        self.center_x = self.node_width * -.5
        self.center_y = self.node_height * -.5

    @staticmethod
    def type():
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
        self.color = self.graph.get_q_color(color)
        LOGGER.debug(f'self.color: {self.color}')

    def set_segments(self, segments):
        self.segments = segments
        LOGGER.debug(f'segments are now: {self.segments}')
        self.update_center()

    def paint(self, painter, option, widget):
        LOGGER.debug('painting...')

        painter.setPen(QtCore.Qt.NoPen)
        painter.setBrush(QtCore.Qt.darkGray)
        painter.drawRoundedRect(self.get_draw_x_position(),
                                self.get_draw_y_position(),
                                self.node_width, self.node_height,
                                GraphSettings.CORNER_RADIUS,
                                GraphSettings.CORNER_RADIUS)

        # Alternative Color when selected -------------------------------------
        if option.state & QtWidgets.QStyle.State_Selected:
            color = QtGui.QColor(self.color).lighter(200)
        else:
            color = QtGui.QColor(self.color)
        LOGGER.debug(f'using color: {color}')
        painter.setBrush(QtGui.QBrush(color))

        # Text ----------------------------------------------------------------
        margin = GraphSettings.MARGIN
        text_option = QtGui.QTextOption()
        text_option.setAlignment(QtCore.Qt.AlignCenter)
        text_option.setWrapMode(QtGui.QTextOption.WrapAnywhere)
        label_rect = QtCore.QRectF(self.get_draw_label_x_position(),
                                   self.get_draw_label_y_position(),
                                   self.node_width - margin * 2,
                                   self.node_height * self.segments - margin * 2)
        painter.setPen(QtGui.QPen(QtCore.Qt.black, 0))
        font = QtGui.QFont()
        font.setWeight(1000)
        # font.setBold(True)
        painter.setFont(font)
        painter.drawRoundedRect(
            self.center_x, self.center_y,
            self.node_width, self.node_height * self.segments,
            GraphSettings.CORNER_RADIUS, GraphSettings.CORNER_RADIUS)
        painter.drawText(label_rect, self.label, text_option)

        # Segments ------------------------------------------------------------
        for i in range(self.segments):
            # Draw an horizontal line in the node to represent limb segments
            if i:
                # Calculate the height of the new line in the node
                height = self.node_height * -.5 + (self.node_height * i)
                point1 = QtCore.QPointF(self.node_width * -.5, height)
                point2 = QtCore.QPointF(self.node_width * .5, height)
                line_color = QtGui.QColor(QtCore.Qt.black)
                line_color.setAlpha(128)
                painter.setPen(QtGui.QPen(line_color, 0))
                painter.drawLine(point1, point2)

    def update_edges(self):
        for edge in self.edgeList:
            edge().adjust()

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
        if change == QtWidgets.QGraphicsItem.ItemPositionChange:
            self.update_edges()

            # store position change
            position = (value.x(), value.y())
            node_size = (
                self.boundingRect().width(),
                self.boundingRect().height())

            self.model.add_position_to_update(self, position)
            self.controller.set_pymel_limb_graph_position()

            self.model.add_size_to_update(self, node_size)
            self.controller.set_pymel_graph_size()
        return super(Node, self).itemChange(change, value)

    def mousePressEvent(self, event):
        self.update()
        QtWidgets.QGraphicsItem.mousePressEvent(self, event)

    def mouseReleaseEvent(self, event):
        self.update()
        QtWidgets.QGraphicsItem.mouseReleaseEvent(self, event)

    def hoverEnterEvent(self, event):
        QtWidgets.QGraphicsItem.hoverEnterEvent(self, event)
        self.model.add_hovered_graph_node(self)

    def hoverLeaveEvent(self, event):
        QtWidgets.QGraphicsItem.hoverLeaveEvent(self, event)
        self.model.remove_hovered_graph_node(self)

    def mouseDoubleClickEvent(self, event):
        self.controller.set_pymel_limb_attributes()
