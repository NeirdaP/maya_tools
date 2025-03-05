import weakref
from typing import Tuple, Dict, Any

from qtpy.QtWidgets import QGraphicsRectItem
from qtpy.QtCore import QRect
from qtpy.QtWidgets import QStyle
from qtpy.QtCore import QPointF
from qtpy.QtCore import Qt
from qtpy.QtCore import QRectF
from qtpy.QtGui import QBrush, QColor, QPen, QFont, QPainter

from smks_core.src.pymonk.settings.graph_settings import GraphSettings
from smks_core.src.python.maths.vectors.data_formats import Vector2D
from smks_core.src.python.object_types import check_type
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
    _default_color = Qt.yellow

    # graph_node_is_hovered = Signal('_AbstractGraphNode')
    # graph_node_no_longer_hovered = Signal('_AbstractGraphNode')

    def __init__(self, limb_node_settings: Dict[str, Any], parent=None):
        super().__init__(parent=parent)
        self._label = limb_node_settings['label']
        self._color = limb_node_settings.get('color', self._default_color)

        self.corner_radii = (GraphSettings.CORNER_RADIUS,
                             GraphSettings.CORNER_RADIUS)
        self.margin = GraphSettings.MARGIN
        self.unit = GraphSettings.GRID_UNIT

        self._edges = []  # should it be stored in the models instead?

        self.setToolTip(self.label)

        self.newPos = QPointF()
        self.setFlag(QGraphicsRectItem.ItemIsMovable)
        self.setFlag(QGraphicsRectItem.ItemIsSelectable)
        self.setFlag(QGraphicsRectItem.ItemSendsGeometryChanges)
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

    def set_node_color(self, color):
        check_type(color, (QColor, Qt.GlobalColor), 'color')
        self._color = color

    def add_edge(self, edge):
        self._edges.append(weakref.ref(edge))
        edge.adjust()

    def edges(self):
        return self._edges

    def update_edges(self):
        for edge in self._edges:
            edge().adjust()

    def set_position(self, position: Vector2D):
        """
        Place the given node at given position and update its edges
        Args:
            position: x, y position
        """
        if not position:
            raise ValueError(f'Expected a position, got {position}')
        q_pos = QPointF(*position)
        self.setPos(q_pos)
        self.update_edges()  # TODO - Restore Later

    def boundingRect(self):
        x, y = self._get_bounding_center()
        width, height = self._get_bounding_dimensions()
        return QRect(x, y, width, height)

    def mousePressEvent(self, event):
        self.update()
        QGraphicsRectItem.mousePressEvent(self, event)

    def mouseReleaseEvent(self, event):
        self.update()
        QGraphicsRectItem.mouseReleaseEvent(self, event)

    def hoverEnterEvent(self, event):
        """TODO - FIX CRASH ISSUES"""
        if self.isUnderMouse():
            # self.model.add_hovered_graph_node(self)  # model is deprecated
            # self.graph_node_is_hovered.emit(self)
            print(f'{self} is under mouse')

        # Call the base class implementation to enable default behavior
        QGraphicsRectItem.hoverEnterEvent(self, event)

    def hoverLeaveEvent(self, event):
        """TODO - FIX CRASH ISSUES"""
        print(f'{self} is no longer under mouse')
        # try:
        #     # self.model.remove_hovered_graph_node(self)  # model is deprecated
        #     # self.graph_node_no_longer_hovered.emit(self)
        #     print(f'{self} is no longer under mouse')
        # except KeyError as e:
        #     pass
        # Call the base class implementation to enable default behavior
        QGraphicsRectItem.hoverLeaveEvent(self, event)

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

        # paint method incomplete. Please use with subclassed behavior.
