import weakref

from qtpy.QtWidgets import QGraphicsItem
from qtpy.QtGui import QPen, QBrush
from qtpy.QtCore import Qt, QPointF, QRect

from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.settings.graph_settings import GraphSettings

from supa.lib.py_tools.qt import smart_widgets as sw


class _AbstractGraphNode(sw.SortableGraphicsItem):
    """
    Abstract Graph Node used in Pymonk Graph view. Can have Edges linking
    toward children nodes and updates some model attributes when selected by
    user.
    Attributes:
        - color
        - graph
    Properties:
        - controller
        - model
        - label
    Methods:
        - set_controller
        - set_model
        - set_node_color
        - add_edge
        - update_edges
    subclassed event methods:
        - mousePressEvent
        - mouseReleaseEvent
        - hoverEnterEvent
        - hoverLeaveEvent
        - mouseDoubleClickEvent
    """
    Type = QGraphicsItem.UserType + 1

    def __init__(self, graph_widget, limb, color=Qt.yellow, *args,
                 **kwargs):
        super(_AbstractGraphNode, self).__init__(*args, **kwargs)
        self._controller = None
        self._model = None

        self.graph = graph_widget
        self.label = limb.label.capitalize()

        self.pen = QPen()

        # Color
        self.color = color

        self.brush = QBrush(self.color)

        self.corner_radii = (GraphSettings.CORNER_RADIUS,
                             GraphSettings.CORNER_RADIUS)
        self.margin = GraphSettings.MARGIN
        self.unit = GraphSettings.GRID_UNIT

        self._edges = []  # should it be stored in the model instead?

        self.setToolTip(self.label)

        self.newPos = QPointF()
        self.setFlag(QGraphicsItem.ItemIsMovable)
        self.setFlag(QGraphicsItem.ItemIsSelectable)
        self.setFlag(QGraphicsItem.ItemSendsGeometryChanges)
        self.setCacheMode(self.DeviceCoordinateCache)
        self.setZValue(1)
        self.setAcceptHoverEvents(True)

    def get_width(self):
        """
        Return node width in pixel base on GRID_UNIT and the amount of x_units.
        :return: self.unit * self.x_units
        :rtype: int
        """
        return self.unit

    def get_height(self):
        """
        Return node height in pixel base on GRID_UNIT and the amount of y_units.
        :return: self.unit * self.x_units
        :rtype: int
        """
        return self.unit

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
        label_height = self.get_height()
        LOGGER.debug(f'label_height: {label_height}')
        return label_height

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

    def _get_label_dimensions(self):
        return self._get_label_width(), self._get_label_height()

    def _get_bounding_dimensions(self):
        """
        Return a couple of pixel values for both width and height, including
        twice the pen width.
        :return: return a tuple with (width, height)
        :rtype: (int, int)
        """
        return [_ + 2 * self.pen.width() for _ in self._get_dimensions()]

    def _get_center(self):
        """
        Get node's center coordinates based on its width and height.
        :return: tuple of x and y coordinates of the node's center.
        :rtype: (int, int)
        """
        return [_ * -.5 for _ in self._get_dimensions()]

    def _get_label_center(self):
        return [_ * -.5 for _ in self._get_label_dimensions()]

    def _get_bounding_center(self):
        """
        Get node's center coordinates based on its width and height (including
        pen width).
        :return: tuple of x and y coordinates of the node's center.
        :rtype: (int, int)
        """
        return [_ * -.5 for _ in self._get_bounding_dimensions()]

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self._model

    def set_controller(self, controller):
        self._controller = controller

    def set_model(self, model):
        self._model = model

    def set_node_color(self, color):
        self.color = self.graph.get_q_color(color)
        LOGGER.debug(f'self.color: {self.color}')

    def add_edge(self, edge):
        self._edges.append(weakref.ref(edge))
        edge.adjust()

    def edges(self):
        return self._edges

    def update_edges(self):
        for edge in self._edges:
            edge().adjust()

    def set_position(self, position):
        """
        Place the given node at given position and update its edges
        :param position: x, y position
        :type position:  (int, int), [int, int]
        """
        if not position:
            raise ValueError(f'Expected a position, got {position}')
        q_pos = QPointF(*position)
        self.setPos(q_pos)
        self.update_edges()

    def boundingRect(self):
        x, y = self._get_bounding_center()
        width, height = self._get_bounding_dimensions()
        return QRect(x, y, width, height)

    def mousePressEvent(self, event):
        self.update()
        QGraphicsItem.mousePressEvent(self, event)

    def mouseReleaseEvent(self, event):
        self.update()
        QGraphicsItem.mouseReleaseEvent(self, event)

    # def hoverEnterEvent(self, event):
    #     # QGraphicsItem.hoverEnterEvent(self, event)
    #     # self.model.hovered_graph_nodes.add(self)
    #     # self.model.add_hovered_graph_node(self)
    #     # super().hoverLeaveEvent(event)
    #     print(f'enter: {self.label}')
    #
    # def hoverLeaveEvent(self, event):
    #     # QGraphicsItem.hoverLeaveEvent(self, event)
    #     # self.model.hovered_graph_nodes.remove(self)
    #     # self.model.remove_hovered_graph_node(self)
    #     # super().hoverLeaveEvent(event)
    #     print(f'leave: {self.label}')

    def hoverEnterEvent(self, event):
        if self.isUnderMouse():
            self.model.add_hovered_graph_node(self)

        # Call the base class implementation to enable default behavior
        QGraphicsItem.hoverEnterEvent(self, event)

    def hoverLeaveEvent(self, event):
        try:
            self.model.remove_hovered_graph_node(self)
        except KeyError as e:
            pass
        # Call the base class implementation to enable default behavior
        QGraphicsItem.hoverLeaveEvent(self, event)
