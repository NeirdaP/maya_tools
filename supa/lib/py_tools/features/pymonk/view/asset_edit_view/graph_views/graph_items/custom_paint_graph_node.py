from collections import OrderedDict

from qtpy import QtCore, QtGui, QtWidgets
from qtpy.QtCore import QPointF, Qt

from smks_core.logging import LOGGER, Indent
from smks_core.rigging.pymonk.settings.graph_settings import GraphSettings

from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items._abstract_graph_node import _AbstractGraphNode


class CustomPaintGraphNode(_AbstractGraphNode):
    """
    Extended AbstractGraphNode that have variable width an height based on it's
    attribute's value.
    for each attribute in add_fk, add_ik, add_ribbon, add_ik_spline
    """
    Type = QtWidgets.QGraphicsItem.UserType + 1

    @staticmethod
    def type():
        return CustomPaintGraphNode.Type

    def __init__(self, graph_widget, limb, *args, **kwargs):
        super(CustomPaintGraphNode, self).__init__(graph_widget, limb, *args,
                                                   **kwargs)
        self._dimensions = (GraphSettings.GRID_UNIT, GraphSettings.GRID_UNIT)
        self._limb = limb
        self.direction_x = self.limb.graph_direction[0]
        self.direction_y = self.limb.graph_direction[1]
        self.segments = self.limb.segments
        self.x_units = self.limb.get_x_units()
        self.y_units = self.limb.get_y_units()
        self.label = self.limb.label
        self.segments = self.limb.segments

    @property
    def limb(self):
        return self._limb

    @property
    def dimensions(self):
        return self._dimensions

    @dimensions.setter
    def dimensions(self, dimensions):
        self._dimensions = dimensions

    def get_width(self):
        """
        Return node width in pixel based on GRID_UNIT and the amount of x_units.
        :return: GraphSettings.GRID_UNIT * self.x_units
        :rtype: int
        """
        unit = self.unit
        x_units = self.x_units
        assert isinstance(unit, int), f'Expected int, got {type(unit)}.'
        # assert isinstance(x_units, int), f'Expected int, got {type(x_units)}.'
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
        # assert isinstance(y_units, int), f'Expected int, got {type(y_units)}.'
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
        LOGGER.debug(f'Returning dimensions: {width}, {height}')
        return width, height

    def boundingRect(self):
        return QtCore.QRectF(*self._get_center(), *self._get_dimensions())

    @staticmethod
    def _get_badge_dimensions():
        """
        Return a couple of pixel values for both width and height.
        :return: return a tuple with (width, height)
        :rtype: (int, int)
        """
        width = GraphSettings.GRID_UNIT
        height = GraphSettings.GRID_UNIT
        LOGGER.debug(f'Returning badge dimensions: {width}, {height}')
        return width, height

    @property
    def min_x(self):
        min_x = self.get_width() * -.5
        LOGGER.debug(f'min_x: {min_x}')
        return min_x

    @property
    def max_x(self):
        max_x = self.get_width() * .5
        LOGGER.debug(f'max_x: {max_x}')
        return max_x

    @property
    def min_y(self):
        min_y = self.get_height() * -.5
        LOGGER.debug(f'min_y: {min_y}')
        return min_y

    @property
    def max_y(self):
        max_y = self.get_height() * .5
        LOGGER.debug(f'max_y: {max_y}')
        return max_y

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
        axis_name = 'xy'[axis]
        axis_min = (self.min_x, self.min_y)[axis]
        axis_units = (self.x_units, self.y_units)[axis]
        LOGGER.info(f'{axis_name} min: {axis_min}')
        LOGGER.info(f'{axis_name} units: {axis_units}')
        grid_unit = self.unit
        step = grid_unit
        first_center = axis_min + (step // 2)
        centers = [first_center + (step * i) for i in range(axis_units)]
        LOGGER.info(f'Returning {len(centers)} {axis_name} centers: {centers}.')
        return centers

    def get_x_centers(self):
        return self.get_axis_centers(0)

    def get_y_centers(self):
        return self.get_axis_centers(1)

    @property
    def slots(self):
        """
        Return a list of slots centers in node's direction order
        :return: slot centers
        :rtype: [QpointF, QPointF, etc...]
        """
        ind = Indent(0)
        x_centers = self.get_x_centers()
        LOGGER.info(f'{self.label} x_centers: {x_centers}')
        y_centers = self.get_y_centers()
        LOGGER.info(f'{self.label} y_centers: {y_centers}')
        true_options = self.limb.true_options.keys()
        direction_x = self.direction_x
        label = self.label

        slots = OrderedDict()
        if direction_x:
            for y, sub_type in zip(y_centers, true_options):
                slots[sub_type] = [(x, y) for x in x_centers]
        else:
            for x, sub_type in zip(x_centers, true_options):
                slots[sub_type] = [(x, y) for y in y_centers]

        # print slots
        LOGGER.info(f'{label} slots ({len(slots)}):')
        for sub_type, slot_centers in slots.items():
            LOGGER.info(f'{ind.nt(1)}- {sub_type} {len(slot_centers)}:')
            for center in slot_centers:
                LOGGER.info(f'{ind.nt(2)}- {center}')
        return slots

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
            node_size = (self.boundingRect().width(),
                         self.boundingRect().height())

            self.model.add_position_to_update(self, position)
            self.controller.store_graph_position()

            self.model.add_size_to_update(self, node_size)
            self.controller.set_pymel_graph_size()
        return super(_AbstractGraphNode, self).itemChange(change, value)

    def paint(self, painter, option, widget):
        ind = Indent(0)
        painter.setPen(QtCore.Qt.NoPen)
        painter.setBrush(QtCore.Qt.darkGray)

        # Alternative Color when selected -------------------------------------
        q_color = QtGui.QColor(self.color)
        if option.state & QtWidgets.QStyle.State_Selected:
            q_color = q_color.lighter(200)

        painter.setBrush(QtGui.QBrush(q_color))

        # Text ----------------------------------------------------------------
        painter.setPen(QtGui.QPen(QtCore.Qt.black, 0))
        font = QtGui.QFont()
        font.setWeight(400)
        font.setPointSize(5)
        font.setBold(True)
        painter.setFont(font)
        painter.drawRoundedRect(*self._get_center(), *self._get_dimensions(),
                                *self.corner_radii)

        label_rect = QtCore.QRectF(*self._get_label_center(),
                                   *self._get_label_dimensions())
        text_option = QtGui.QTextOption()
        text_option.setAlignment(Qt.AlignTop | Qt.AlignLeft)

        text_option.setWrapMode(QtGui.QTextOption.WrapAnywhere)
        painter.drawText(label_rect, self.label, text_option)

        # Splits --------------------------------------------------------------
        splits = self.get_splits()
        if not splits:
            return
        # Draw split lines across the node to represent the limb's segments.
        splits_line_color = QtGui.QColor(QtCore.Qt.black)
        splits_line_color.setAlpha(128)
        for p1, p2 in splits:
            painter.setPen(QtGui.QPen(splits_line_color, 0))
            painter.drawLine(QPointF(*p1), QPointF(*p2))
