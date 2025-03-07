import weakref
from typing import Tuple, Dict, Any, List

from qtpy.QtWidgets import QGraphicsRectItem
from qtpy.QtCore import QRect
from qtpy.QtWidgets import QStyle
from qtpy.QtCore import QPointF
from qtpy.QtCore import Qt
from qtpy.QtGui import QBrush, QColor, QPen, QFont, QPainter

from smks_core.src.colors.enums import RGBColor
from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.settings.utils import (
    get_dimensions_from_units,
    get_center_from_dimensions,
    get_label_dimensions,
    get_axis_centers)
from smks_core.src.pymonk.settings.enums import GraphSettings
from smks_core.src.python.maths.vectors.data_formats import Vector2
from smks_core.src.python.object_types import check_type, validate_typed_value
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

    # graph_node_is_hovered = Signal('_AbstractGraphNode')
    # graph_node_no_longer_hovered = Signal('_AbstractGraphNode')

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._label = 'Abstract Node'
        self._color = self.default_color
        self._outline_color = RGBColor.BLACK
        self._pen_style = 'solid'
        self._outline_width = 1
        self._corner_radius = 0
        self._margin = 1

        self._splits = None
        self._shape_rect = QRect()
        self._label_rect = QRect()

        self._edges = []  # should it be stored in the models instead?

        self.setFlag(QGraphicsRectItem.ItemIsMovable)
        self.setFlag(QGraphicsRectItem.ItemIsSelectable)
        self.setFlag(QGraphicsRectItem.ItemSendsGeometryChanges)
        self.setCacheMode(self.DeviceCoordinateCache)
        self.setZValue(1)
        self.setAcceptHoverEvents(True)

    # region Properties
    @property
    def default_color(self):
        return Qt.yellow

    @property
    def color(self):
        return self._color

    @property
    def corner_radii(self):
        return (self._corner_radius, ) *2

    @property
    def font(self):
        font = QFont()
        font.setWeight(400)
        font.setPointSize(5)
        font.setBold(True)
        return font

    @property
    def fill_color(self):
        return self.color

    @property
    def outline_color(self):
        return self._outline_color

    @property
    def text_color(self):
        return self.outline_color

    @property
    def outline_width(self):
        return self._outline_width

    @property
    def text_width(self):
        return self.outline_width

    @property
    def pen_style(self) -> Qt.PenStyle:
        if self._pen_style == 'solid':
            return Qt.SolidLine
        elif self._pen_style == 'dot':
            return Qt.DotLine
        raise ValueError(f'Unable to define a pen style from: '
                         f'{self._pen_style})')

    @property
    def highlighted_fill_color(self):
        # return self.fill_color.lighter(150)
        return QColor(Qt.white)

    @property
    def label(self) -> str:
        return self._label

    @property
    def unit(self):
        return GraphSettings.GRID_UNIT

    @property
    def margin(self):
        return self._margin

    @property
    def splits(self):
        return self._splits

    @property
    def dimensions(self):
        raise DeprecationWarning('Stop using this')
        return get_dimensions_from_units(self.unit, self.units)

    @property
    def center(self):
        raise DeprecationWarning('Stop using this')
        return get_center_from_dimensions(self.dimensions)

    @property
    def x_centers(self):
        raise DeprecationWarning('Stop using this')
        return get_axis_centers(self.unit, self.units, 0)

    @property
    def y_centers(self):
        raise DeprecationWarning('Stop using this')
        return get_axis_centers(self.unit, self.units, 1)

    @property
    def x_guide_centers(self):
        raise DeprecationWarning('Stop using this')
        return get_axis_centers(self.unit, self.guide_units, 0)

    @property
    def y_guide_centers(self):
        raise DeprecationWarning('Stop using this')
        return get_axis_centers(self.unit, self.guide_units, 1)

    @property
    def label_dimensions(self):
        raise DeprecationWarning('Stop using this')
        return get_label_dimensions(self.dimensions, self.margin)

    @property
    def label_center(self):
        raise DeprecationWarning('Stop using this')
        return get_center_from_dimensions(self.label_dimensions)

    @property
    def shape_rect(self):
        return self._shape_rect

    @property
    def label_rect(self):
        return self._label_rect
    # endregion

    # region Public Methods
    def set_label(self, label: str):
        check_type(label, str, 'new_label')
        self._label = label
        self.setToolTip(label)

    def set_color(self, color):
        check_type(color, RGBColor, 'color')
        # self.get_q_color(limb_node_settings['color'])
        self._color = color.value

    def set_outline_color(self, color: RGBColor):
        check_type(color, RGBColor, 'color')
        self._outline_color = color

    def set_position(self, position: Vector2):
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

    def set_splits(self, splits: List[Tuple[Vector2, Vector2]]):
        self._splits = splits

    def set_corner_radius(self, radius: float):
        self._corner_radius = radius

    def set_margin(self, margin: int):
        self._margin = margin

    def set_shape_rect(self, top_x: int, top_y: int, width: int, height: int):
        self._shape_rect = QRect(top_x, top_y, width, height)

    def set_label_rect(self, top_x: int, top_y: int, width: int, height: int):
        self._label_rect = QRect(top_x, top_y, width, height)

    def set_pen_style(self, pen_style):
        self._pen_style = pen_style

    def add_edge(self, edge):
        self._edges.append(weakref.ref(edge))
        edge.adjust()

    def edges(self):
        return self._edges

    def update_edges(self):
        for edge in self._edges:
            edge().adjust()

    def boundingRect(self):
        return self.shape_rect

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
            color = self.highlighted_fill_color
        else:
            color = self.fill_color
        brush = QBrush(QColor(*color))
        painter.setBrush(brush)

        # Text ----------------------------------------------------------------
        pen = QPen(QColor(*self.text_color.value))
        pen.setWidth(self.text_width)
        pen.setStyle(self.pen_style)
        painter.setPen(pen)
        painter.setFont(self.font)

        # paint method incomplete. Please use with subclassed behavior.
    # endregion
