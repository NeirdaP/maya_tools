from collections import OrderedDict
from typing import Tuple

from qtpy.QtWidgets import QGraphicsItem
from qtpy.QtCore import QPointF, Qt, QRectF
from qtpy.QtGui import QPen, QTextOption

from smks_core.logging import LOGGER
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.settings.graph_settings import GraphSettings
from smks_core.python.maths_constants import AXES_2D

from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    _abstract_graph_node import _AbstractGraphNode
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.\
    exceptions import NodeDirectionError


class _AbstractOrientedGraphNode(_AbstractGraphNode):
    """
    Extended AbstractGraphNode that has a direction and variable width a height
    based on its attributes' value.
    for each attribute in add_fk, add_ik, add_ribbon, add_ik_spline
    """
    Type = QGraphicsItem.UserType + 1

    def type(self):
        return _AbstractOrientedGraphNode.Type

    @staticmethod
    def _get_badge_dimensions() -> Tuple[int, int]:
        """
        Returns:
            Tuple of pixel dimensions (width, height)
        """
        width = GraphSettings.GRID_UNIT
        height = GraphSettings.GRID_UNIT
        return width, height

    def __init__(self,
                 graph_widget,
                 limb: MayaLimb,
                 *args, **kwargs):
        super().__init__(graph_widget, limb, *args, **kwargs)
        # limb settings
        self._direction_x = limb.attribute.graph_direction[0]
        self._direction_y = limb.attribute.graph_direction[1]
        self._secondary_direction_x = (
            limb.attribute.secondary_graph_direction)[0]
        self._secondary_direction_y = (
            limb.attribute.secondary_graph_direction)[1]
        self._segments = limb.attribute.segments
        self._sub_parts = limb.elements.sub_parts
        self._guide_sub_parts = limb.elements.guide_sub_parts
        self._x_units = limb.graph_representation.get_x_units()
        self._y_units = limb.graph_representation.get_y_units()
        self._x_guide_units = limb.graph_representation.get_x_guide_units()
        self._y_guide_units = limb.graph_representation.get_y_guide_units()


        # dimensions property's private attribute
        self._dimensions = (GraphSettings.GRID_UNIT, GraphSettings.GRID_UNIT)

        # optional callback for position update
        self._position_callback = None

    @property
    def direction_x(self):
        return self._direction_x

    @property
    def direction_y(self):
        return self._direction_y

    @property
    def secondary_direction_x(self):
        return self._secondary_direction_x

    @property
    def secondary_direction_y(self):
        return self._secondary_direction_y

    @property
    def segments(self):
        return self._segments

    @property
    def x_units(self):
        return self._x_units

    @property
    def y_units(self):
        return self._y_units

    @property
    def x_guide_units(self):
        return self._x_guide_units

    @property
    def y_guide_units(self):
        return self._y_guide_units

    @property
    def sub_parts(self):
        return self._sub_parts

    @property
    def guide_sub_parts(self):
        return self._guide_sub_parts

    @property
    def dimensions(self):
        return self._dimensions

    @dimensions.setter
    def dimensions(self, dimensions):
        self._dimensions = dimensions

    @property
    def position_callback(self):
        """
        :return: stored position_callback.
        :rtype: function, None.
        """
        return self._position_callback

    @property
    def text_option(self):
        text_option = QTextOption()
        text_option.setAlignment(Qt.AlignTop | Qt.AlignLeft)

        text_option.setWrapMode(QTextOption.WrapAnywhere)
        return text_option

    @property
    def min_x(self):
        min_x = self.get_width() * -.5
        return min_x

    @property
    def max_x(self):
        max_x = self.get_width() * .5
        return max_x

    @property
    def min_y(self):
        min_y = self.get_height() * -.5
        return min_y

    @property
    def max_y(self):
        max_y = self.get_height() * .5
        return max_y

    def _get_slots_from_centers_and_sub_parts(self, x_centers, y_centers,
                                              sub_parts):
        direction_x = self.direction_x
        direction_y = self.direction_y
        secondary_direction_x = self.secondary_direction_x
        secondary_direction_y = self.secondary_direction_y
        slots = OrderedDict()
        if direction_x and not direction_y:
            if direction_x < 0:
                x_centers.reverse()
            if secondary_direction_y < 0:
                y_centers.reverse()
            for y, sub_type in zip(y_centers, sub_parts):
                slots[sub_type] = [(x, y) for x in x_centers]
        elif direction_y and not direction_x:
            if direction_y < 0:
                y_centers.reverse()
            if secondary_direction_x < 0:
                x_centers.reverse()
            for x, sub_type in zip(x_centers, sub_parts):
                slots[sub_type] = [(x, y) for y in y_centers]
        else:
            NodeDirectionError(f'Expected one direction x or y, got: '
                               f'{direction_x}, {direction_y}.')
        return slots



    @property
    def slots(self):
        """
        Return a list of slots centers in node's direction order
        :return: slot centers
        :rtype: [QpointF, QPointF, etc...]
        """
        return self._get_slots_from_centers_and_sub_parts(self.get_x_centers(),
                                                          self.get_y_centers(),
                                                          self.sub_parts.keys())

    @property
    def guide_slots(self):
        """
        Return a list of slots centers in node's direction order
        :return: slot centers
        :rtype: [QpointF, QPointF, etc...]
        """
        return self._get_slots_from_centers_and_sub_parts(
            self.get_guide_x_centers(), self.get_guide_y_centers(),
            self.guide_sub_parts)

    def set_position_callback(self, callback):
        """
        Set a position callback that will be executed every time the item's
        position changes.
        :param callback: optional callback to be executed when item's position
        changes.
        :type callback: function
        """
        self._position_callback = callback

    def get_width(self):
        """
        Return node width in pixel based on GRID_UNIT and the amount of x_units.
        :return: GraphSettings.GRID_UNIT * self.x_units
        :rtype: int
        """
        unit = self.unit
        x_units = self.x_units
        assert isinstance(unit, int), f'Expected int, got {type(unit)}.'
        assert(int(x_units) == x_units), f'Expected int, got {type(x_units)}.'
        return unit * x_units

    def get_height(self):
        """
        Return node height in pixel base on GRID_UNIT and the amount of y_units.
        :return: GraphSettings.GRID_UNIT * self.x_units
        :rtype: int
        """
        unit = GraphSettings.GRID_UNIT
        y_units = self.y_units
        assert isinstance(unit, int), f'Expected int, got {type(unit)}.'
        assert (int(y_units) == y_units), f'Expected int, got {type(y_units)}.'
        return unit * y_units

    def _get_dimensions(self):
        """
        Return a couple of pixel values for both width and height.
        :return: return a tuple with (width, height)
        :rtype: (int, int)
        """
        width = self.get_width()
        height = self.get_height()
        return width, height

    def get_splits(self):
        """
        :return: list of tuples, each representing 2 point coordinates (x1, y1),
        (x2, y2)
        :rtype: [(tuple, tuple), (tuple, tuple), ...]
        """
        splits = []
        x_units = self.x_units
        y_units = self.y_units
        if all([x_units == 1, y_units == 1]):
            return splits

        unit = self.unit
        min_x = self.min_x
        max_x = self.max_x
        min_y = self.min_y
        max_y = self.max_y

        width = self.get_width()
        height = self.get_height()

        if x_units > 1:
            first_split = min_x + unit
            for i in range(x_units - 1):
                x_split_points = []
                for y in (min_y, max_y):
                    x = first_split + (GraphSettings.GRID_UNIT * i)
                    if x > width:
                        raise ValueError('x cannot be superior to width.')
                    x_split_points.append((x, y))
                splits.append(x_split_points)

        if self.y_units > 1:
            first_split = min_y + self.unit
            for i in range(self.y_units - 1):
                y_split_points = []
                for x in (min_x, max_x):
                    y = first_split + (GraphSettings.GRID_UNIT * i)
                    if y > height:
                        raise ValueError('y cannot be superior to height.')
                    y_split_points.append((x, y))
                splits.append(y_split_points)
        return splits

    def get_axis_centers(self, axis):
        """
        Get a list of center on specified axis based on the same axis units.
        :param axis: axis index (0 for x, 1 for y)
        :type axis: int
        :return:
        :rtype:
        """
        axis_name = AXES_2D[axis]
        axis_min = (self.min_x, self.min_y)[axis]
        axis_units = (self.x_units, self.y_units)[axis]
        grid_unit = self.unit
        step = grid_unit
        first_center = axis_min + (step // 2)
        centers = [first_center + (step * i) for i in range(axis_units)]
        return centers

    def get_guide_axis_centers(self, axis):
        """
        Get a list of center on specified axis based on the same axis units.
        :param axis: axis index (0 for x, 1 for y)
        :type axis: int
        :return:
        :rtype:
        """
        axis_name = AXES_2D[axis]
        axis_min = (self.min_x, self.min_y)[axis]
        axis_units = (self.x_guide_units, self.y_guide_units)[axis]
        grid_unit = self.unit
        step = grid_unit
        first_center = axis_min + (step // 2)
        centers = [first_center + (step * i) for i in range(axis_units)]
        return centers

    def get_x_centers(self):
        return self.get_axis_centers(0)

    def get_y_centers(self):
        return self.get_axis_centers(1)

    def get_guide_x_centers(self):
        return self.get_guide_axis_centers(0)

    def get_guide_y_centers(self):
        return self.get_guide_axis_centers(1)

    def boundingRect(self):
        return QRectF(*self._get_center(), *self._get_dimensions())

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
        if change == QGraphicsItem.ItemPositionChange:
            self.update_edges()

            # store position change
            position = (value.x(), value.y())
            node_size = (self.boundingRect().width(),
                         self.boundingRect().height())

            if self.position_callback:
                self.controller.add_position_to_update(self, position)
                try:
                    self.position_callback()
                    # self.model.add_size_to_update(self, node_size)
                    # self.controller.set_pymel_graph_size()

                except RuntimeError as e:
                    LOGGER.error(str(e))
        return super().itemChange(change, value)

    def paint(self, painter, option, widget):
        super().paint(painter, option, widget)

        # Paint Main Shape ----------------------------------------------------
        painter.drawRoundedRect(*self._get_center(), *self._get_dimensions(),
                                *self.corner_radii)

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)

        # Paint Split Lines ---------------------------------------------------
        splits = self.get_splits()
        if not splits:
            return
        # Draw split lines across the node to represent the limb's segments.
        splits_line_color = self.outline_color
        splits_line_color.setAlpha(128)

        for p1, p2 in splits:
            painter.setPen(QPen(splits_line_color, 0))
            painter.drawLine(QPointF(*p1), QPointF(*p2))
