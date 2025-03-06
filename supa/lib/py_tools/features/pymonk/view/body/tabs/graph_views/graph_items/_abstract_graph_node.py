import weakref
from typing import Tuple, Dict, Any

from qtpy.QtWidgets import QGraphicsRectItem
from qtpy.QtCore import QRect
from qtpy.QtWidgets import QStyle
from qtpy.QtCore import QPointF
from qtpy.QtCore import Qt
from qtpy.QtCore import QRectF
from qtpy.QtGui import QBrush, QColor, QPen, QFont, QPainter

from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.settings.graph_settings import GraphSettings
from smks_core.src.python.maths.vectors.data_formats import Vector2
from smks_core.src.python.object_types import check_type, validate_typed_value
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.utils import (
    get_dimensions_from_units, get_splits, get_axis_centers,
    get_label_dimensions, get_center_from_dimensions)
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

    def __init__(self, limb_node_settings: Dict[str, Any], parent=None):
        super().__init__(parent=parent)
        self.label = limb_node_settings['label']
        self._color = limb_node_settings.get('color', self.default_color)

        self.graph_offset = limb_node_settings['graph_offset']

        self.direction: Vector2 = validate_typed_value(
                limb_node_settings['direction'], Vector2)

        self.secondary_direction: Vector2 = validate_typed_value(
            limb_node_settings['secondary_direction'], Vector2)

        self.segments: int = validate_typed_value(
                limb_node_settings['segments'], int)

        self.sub_parts: Dict = validate_typed_value(
                limb_node_settings['sub_parts'], dict)

        self.guide_sub_parts: Tuple[str, str] = validate_typed_value(
            limb_node_settings['guide_sub_parts'], tuple)

        self.units: Vector2 = validate_typed_value(
                limb_node_settings['units'], Vector2)

        self.guide_units: Vector2 = validate_typed_value(
                limb_node_settings['guide_units'], Vector2)

        self._edges = []  # should it be stored in the models instead?

        self.setToolTip(self.label)

        self.newPos = QPointF()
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
        return (GraphSettings.CORNER_RADIUS, ) *2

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
        return QColor(self.color)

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
    def label(self) -> str:
        return self._label

    @label.setter
    def label(self, new_label: str):
        check_type(new_label, str, 'new_label')
        self._label = new_label

    @property
    def unit(self):
        return GraphSettings.GRID_UNIT

    @property
    def margin(self):
        return GraphSettings.MARGIN

    @property
    def dimensions(self):
        return get_dimensions_from_units(self.unit, self.units)

    @property
    def center(self):
        return get_center_from_dimensions(self.dimensions)

    @property
    def splits(self):
        return get_splits(self.unit, self.units, self.dimensions)

    @property
    def x_centers(self):
        return get_axis_centers(self.unit, self.units, 0)

    @property
    def y_centers(self):
        return get_axis_centers(self.unit, self.units, 1)

    @property
    def x_guide_centers(self):
        return get_axis_centers(self.unit, self.guide_units, 0)

    @property
    def y_guide_centers(self):
        return get_axis_centers(self.unit, self.guide_units, 1)

    @property
    def label_dimensions(self):
        return get_label_dimensions(self.dimensions, self.margin)

    @property
    def label_center(self):
        return get_center_from_dimensions(self.label_dimensions)

    @property
    def label_rect(self):
        return QRectF(*self.label_center, *self.label_dimensions)
    # endregion

    # region Public Methods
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

    def boundingRect(self):
        return QRect(*self.center, *self.dimensions)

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
    # endregion

    # # region Private Methods
    # def _initialize(self, unit, units, guide_units, margin):
    #     LOGGER.info('')
    #     LOGGER.info(f'initializing node {self} from')
    #     LOGGER.info(f'unit: {unit}')
    #     LOGGER.info(f'units: {units}')
    #     LOGGER.info(f'guide_units: {guide_units}')
    #     LOGGER.info(f'margin: {margin}')
    #
    #     dimensions = get_dimensions_from_units(unit, units)
    #     self.dimensions = dimensions
    #     self.center = get_center_from_dimensions(dimensions)
    #     # self.bounding_box = get_bounding_box_from_dimensions(dimensions)
    #     self.splits = get_splits(unit, units, dimensions)
    #     self.x_centers = get_axis_centers(unit, units, 0)
    #     self.y_centers = get_axis_centers(unit, units, 1)
    #     self.x_guide_centers = get_axis_centers(unit, guide_units, 0)
    #     self.y_guide_centers = get_axis_centers(unit, guide_units, 1)
    #     self.label_dimensions = get_label_dimensions(dimensions, margin)
    #     self.label_center = get_center_from_dimensions(dimensions)
    #
    #     LOGGER.info(f'self.dimensions: {self.dimensions}')
    #     LOGGER.info(f'self.center: {self.center}')
    #     LOGGER.info(f'self.splits: {self.splits}')
    #     LOGGER.info(f'self.x_centers: {self.x_centers}')
    #     LOGGER.info(f'self.y_centers: {self.y_centers}')
    #     LOGGER.info(f'self.x_guide_centers: {self.x_guide_centers}')
    #     LOGGER.info(f'self.y_guide_centers: {self.y_guide_centers}')
    #     LOGGER.info(f'self.label_dimensions: {self.label_dimensions}')
    #     LOGGER.info(f'self.label_center: {self.label_center}')
    #
    # # endregion
