import weakref
from typing import Tuple

from qtpy.QtCore import QRect, Signal
from qtpy.QtWidgets import QGraphicsItem
from qtpy.QtWidgets import QStyle
from qtpy.QtCore import QPointF
from qtpy.QtCore import Qt
from qtpy.QtCore import QRectF
from qtpy.QtGui import QBrush, QColor, QPen, QFont, QPainter

from smks_core.src.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.settings.graph_settings import GraphSettings
from supa.lib.py_tools.qt.widgets.graphics_items.sortable_graphics_item import(
    SortableGraphicsItem)


class _AbstractGraphNode(SortableGraphicsItem):
    """
    Abstract Graph Node used in Pymonk Graph view. Can have Edges linking
    toward children nodes and updates some models attributes when selected by
    user.
    Attributes:
        - color
        - graph
    Properties:
        - controller
        - models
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
    Type = SortableGraphicsItem.Type + 1

    graph_node_is_hovered = Signal('_AbstractGraphNode')
    graph_node_no_longer_hovered = Signal('_AbstractGraphNode')
    position_changed = Signal('_AbstractGraphNode', QPointF)

    def __init__(self,
                 graph_widget,
                 limb: MayaLimb,
                 color=Qt.yellow,
                 parent=None):
        super().__init__(parent=parent)
        # self._controller = None  # Deprecated
        # self._model = None  # Deprecated

        self._graph = graph_widget
        self._label = limb.unique_label.capitalize()

        # Color
        self._color = color

        self.corner_radii = (GraphSettings.CORNER_RADIUS,
                             GraphSettings.CORNER_RADIUS)
        self.margin = GraphSettings.MARGIN
        self.unit = GraphSettings.GRID_UNIT

        self._edges = []  # should it be stored in the models instead?

        self.setToolTip(self.label)

        self.newPos = QPointF()
        self.setFlag(QGraphicsItem.ItemIsMovable)
        self.setFlag(QGraphicsItem.ItemIsSelectable)
        self.setFlag(QGraphicsItem.ItemSendsGeometryChanges)
        self.setCacheMode(self.DeviceCoordinateCache)
        self.setZValue(1)
        self.setAcceptHoverEvents(True)

    @property
    def font(self):
        font = QFont()
        font.setWeight(400)
        font.setPointSize(5)
        font.setBold(True)
        return font

    @property
    def pen(self):
        pen = QPen(self.outline_color)
        pen.setWidth(1)
        return pen

    @property
    def fill_color(self):
        return QColor(self._color)

    @property
    def outline_color(self):
        return QColor(Qt.black)

    @property
    def brush(self):
        return QBrush(self.fill_color)

    @property
    def highlighted_fill_color(self):
        # return self.fill_color.lighter(150)
        return QColor(Qt.white)

    @property
    def highlighted_brush(self):
        return QBrush(self.highlighted_fill_color)

    @property
    def label(self):
        return self._label

    @label.setter
    def label(self, new_label):
        self._label = new_label

    @property
    def graph(self):
        return self._graph

    @property
    def label_rect(self):
        return QRectF(*self._get_label_center(), *self._get_label_dimensions())

    # @property
    # def controller(self):
    #     return self._controller

    # @property
    # def model(self):
    #     """Deprecated"""
    #     return self._model

    def get_width(self) -> int:
        """
        Returns:
            node width in pixel unit * self.x_units.
        """
        return self.unit

    def get_height(self) -> int:
        """
        Returns:
            Node height in pixels (self.unit * self.x_units)
        """
        return self.unit

    def _get_label_width(self) -> int:
        """
        Returns:
             Smaller width: width - (2 * margin)
        """
        label_width = self.get_width() - (self.margin * 2)
        return label_width

    def _get_label_height(self) -> int:
        """
        Returns:
            Smaller height: height - (2 * margin)
        """
        label_height = self.get_height()
        return label_height

    def _get_dimensions(self) -> Tuple[int, int]:
        """
        Returns:
            A couple of pixel values for both width and height (width, height).
        """
        unit = self.unit
        width = unit
        height = unit
        return width, height

    def _get_label_dimensions(self) -> Tuple[int, int]:
        return self._get_label_width(), self._get_label_height()

    def _get_bounding_dimensions(self) -> Tuple[int, int]:
        """
        Returns:
            A couple of pixel values for both width and height, including
            twice the pen width.
        """
        return tuple(_ + 2 * self.pen.width() for _ in self._get_dimensions())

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

    def set_controller(self, controller):
        self._controller = controller

    def set_model(self, model):
        self._model = model

    def set_node_color(self, color):
        assert isinstance(color, (QColor, Qt.GlobalColor)), (
            f'Expected a QColor, got: {color} of type: {type(color)}.')
        self._color = color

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

    def hoverEnterEvent(self, event):
        if self.isUnderMouse():
            # self.model.add_hovered_graph_node(self)  # model is deprecated
            self.graph_node_is_hovered.emit(self)

        # Call the base class implementation to enable default behavior
        QGraphicsItem.hoverEnterEvent(self, event)

    def hoverLeaveEvent(self, event):
        try:
            # self.model.remove_hovered_graph_node(self)  # model is deprecated
            self.graph_node_no_longer_hovered.emit(self)
        except KeyError as e:
            pass
        # Call the base class implementation to enable default behavior
        QGraphicsItem.hoverLeaveEvent(self, event)

    def paint(self, painter, option, widget):
        painter.setRenderHint(QPainter.Antialiasing)
        # Alternative Color when selected -------------------------------------
        if option.state & QStyle.State_Selected:
            painter.setBrush(self.highlighted_brush)
        else:
            painter.setBrush(self.brush)

        # Text ----------------------------------------------------------------
        painter.setPen(self.pen)
        painter.setFont(self.font)
