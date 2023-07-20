from collections import OrderedDict

from qtpy import QtCore, QtGui, QtWidgets
from qtpy.QtCore import QPointF, Qt

from smks_core.logging import LOGGER, Indent
from smks_core.rigging.pymonk.settings.graph_settings import GraphSettings

from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items._abstract_graph_node import AbstractGraphNode


class CustomPaintGraphNode(AbstractGraphNode):
    """
    Extended AbstractGraphNode that have variable width an height based on it's
    attribute's value.
    for each attribute in add_fk, add_ik, add_ribbon, add_ik_spline
    """
    Type = QtWidgets.QGraphicsItem.UserType + 1

    @staticmethod
    def type():
        return CustomPaintGraphNode.Type

    def __init__(self, graph_widget, label=None, *args, **kwargs):
        super(CustomPaintGraphNode, self).__init__(graph_widget, label=label,
                                                   *args, **kwargs)
        self._dimensions = (GraphSettings.GRID_UNIT, GraphSettings.GRID_UNIT)
        self._missing_attributes = []
        self._segments = 1
        self._add_fk = 0
        self._add_ik = 0
        self._add_ribbon = 0
        self._add_ik_spline = 0
        self._direction_x = 1
        self._direction_y = 0

    @property
    def segments(self):
        return self._segments

    @property
    def direction_x(self):
        return self._direction_x

    @direction_x.setter
    def direction_x(self, direction_x):
        integer_direction_x = int(direction_x)
        assert direction_x == integer_direction_x, f'Expected an integer ' \
                                                   f'value, got: {direction_x}.'
        self._direction_x = integer_direction_x

    @property
    def direction_y(self):
        return self._direction_y

    @direction_y.setter
    def direction_y(self, direction_y):
        integer_direction_y = int(direction_y)
        assert direction_y == integer_direction_y, f'Expected an integer ' \
                                                   f'value, got: {direction_y}.'
        self._direction_y = integer_direction_y

    @property
    def add_fk(self):
        return self._add_fk

    @property
    def add_ik(self):
        return self._add_ik

    @property
    def add_ribbon(self):
        return self._add_ribbon

    @property
    def add_ik_spline(self):
        return self._add_ik_spline

    @property
    def missing_attributes(self):
        return self._missing_attributes

    @property
    def options_table(self):
        return OrderedDict([('fk', self.add_fk),
                            ('ik', self.add_ik),
                            ('ribbon', self.add_ribbon),
                            ('ik_spline', self.add_ik_spline)])

    @property
    def options(self):
        return self.options_table.values()

    @property
    def x_units(self):
        if self.direction_x:
            return self.segments * self.direction_x
        else:
            return max(sum(self.options), 1)

    @property
    def y_units(self):
        if self.direction_y:
            return self.segments * self.direction_y
        else:
            return max(sum(self.options), 1)

    @property
    def dimensions(self):
        return self._dimensions

    @dimensions.setter
    def dimensions(self, dimensions):
        self._dimensions = dimensions

    def get_width(self):
        """
        Return node width in pixel base on GRID_UNIT and the amount of x_units.
        :return: GraphSettings.GRID_UNIT * self.x_units
        :rtype: int
        """
        unit = GraphSettings.GRID_UNIT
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
        # return self.rect().size()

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
        LOGGER.debug(f'label: {self.label}')
        LOGGER.debug(f'self.segments: {self.segments}')
        if all([self.x_units == 1, self.y_units == 1]):
            LOGGER.debug('Returning empty list...')
            return []
        center_x, center_y = self._get_center()
        width, height = self._get_dimensions()

        LOGGER.debug(f'center: {center_x}, {center_y}')
        LOGGER.debug(f'dimensions: {width}, {height}')

        min_x = self.min_x
        max_x = self.max_x
        min_y = self.min_y
        max_y = self.max_y

        LOGGER.debug(f'self.direction_x: {self.direction_x}')
        LOGGER.debug(f'self.direction_y: {self.direction_y}')
        LOGGER.debug(f'self.x_units: {self.x_units}')
        LOGGER.debug(f'self.y_units: {self.y_units}')
        if self.x_units > 1:
            first_split = min_x + self.unit
            for i in range(self.x_units - 1):
                x_split_points = []
                for y in (min_y, max_y):
                    x = first_split + (GraphSettings.GRID_UNIT * i)
                    if x > width:
                        raise ValueError('x cannot be superior to width.')
                    x_split_points.append((x, y))
                LOGGER.debug(f'appending x_split_points: {x_split_points}')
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
                LOGGER.debug(f'appending y_split_points: {y_split_points}')
                splits.append(y_split_points)
        return splits

    def get_x_centers(self):
        grid_unit = GraphSettings.GRID_UNIT
        step = grid_unit
        first_center = self.min_x + (step // 2)
        x_centers = []
        for i in range(self.x_units):
            x_centers.append(first_center + (step * i))
        return x_centers

    def get_y_centers(self):
        grid_unit = GraphSettings.GRID_UNIT
        step = grid_unit
        first_center = self.min_y + (step // 2)
        y_centers = []
        for i in range(self.y_units):
            y_centers.append(first_center + (step * i))
        return y_centers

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
        true_options = self.true_options.keys()

        x_centers_amount = len(x_centers)
        y_centers_amount = len(y_centers)
        true_options_amount = len(true_options)

        slots = OrderedDict()
        if self.direction_x:
            # iterate on secondary axis (Y) first
            assert y_centers_amount == true_options_amount, \
                f'Expected same amount of y_centers as true_options, got: ' \
                f'{y_centers_amount}, {true_options_amount}.'
            assert x_centers_amount == self.segments, \
                f'Expected same amount of x_centers as self.segments, got: ' \
                f'{x_centers_amount}, {self.segments}.'
            for y, sub_type in zip(y_centers, true_options):
                slots[sub_type] = [(x, y) for x in x_centers]
        else:
            # iterate on secondary axis (X) first
            assert x_centers_amount == true_options_amount, \
                f'Expected same amount of x_centers as true_options, got: ' \
                f'{x_centers_amount}, {true_options_amount}.'
            assert y_centers_amount == self.segments, \
                f'Expected same amount of y_centers as self.segments, got: ' \
                f'{y_centers_amount}, {self.segments}.'
            for x, sub_type in zip(x_centers, true_options):
                slots[sub_type] = [(x, y) for y in y_centers]

        # print slots
        LOGGER.info(f'{self.label} slots ({len(slots)}):')
        for sub_type, slot_centers in slots.items():
            LOGGER.info(f'{ind.nt(1)}- {sub_type} {len(slot_centers)}:')
            for center in slot_centers:
                LOGGER.info(f'{ind.nt(2)}- {center}')
        return slots

    # def get_slots_slice(self, weight, sub_type='fk'):
    #     """
    #
    #     :param weight:
    #     :type weight: int
    #     :param sub_type:
    #     :type sub_type: str
    #     :return:
    #     :rtype: list
    #     """
    #     if not self.add_fk:
    #         return []
    #     segments = self.segments
    #     LOGGER.info(f'segments: {segments}')
    #     start_index = segments * weight
    #     LOGGER.info(f'start_index: {start_index}')
    #     end_index = segments * (weight + 1)
    #     LOGGER.info(f'end_index: {end_index}')
    #     if start_index < 0:
    #         raise ValueError('start_index cannot be inferior to 0.')
    #     if end_index < 1:
    #         raise ValueError('end_index cannot be inferior to 1.')
    #     LOGGER.info(f'{self.label} {sub_type} slice: '
    #                 f'[{start_index}:{end_index}]')
    #
    #     slots = self.get_slots()
    #     slots_slice = slots[start_index:end_index]
    #     LOGGER.info(f'{self.label} {sub_type}_slots ({len(slots_slice)}):')
    #     for slot in slots_slice:
    #         LOGGER.info(f'{SPACE}- {slot}')
    #     return slots_slice

    @property
    def true_options(self):
        true_options = {key: value for key, value in self.options_table.items()
                        if value is True}
        LOGGER.info(f'true_options: {true_options}')
        return true_options

    def get_fk_slots(self):
        LOGGER.info(f'{self.label} self.add_fk: {self.add_fk}')
        return self.slots.get('fk', tuple())

    def get_ik_slots(self):
        LOGGER.info(f'{self.label} self.add_ik: {self.add_ik}')
        return self.slots.get('ik', tuple())

    def get_ribbon_slots(self):
        LOGGER.info(f'{self.label} self.add_ribbon: {self.add_ribbon}')
        return self.slots.get('ribbon', tuple())

    def get_ik_spline_slots(self):
        LOGGER.info(f'{self.label} self.add_ik_spline: {self.add_ik_spline}')
        return self.slots.get('ik_spline', tuple())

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
            self.controller.set_pymel_limb_graph_position()

            self.model.add_size_to_update(self, node_size)
            self.controller.set_pymel_graph_size()
        return super(AbstractGraphNode, self).itemChange(change, value)

    def paint(self, painter, option, widget):
        painter.setPen(QtCore.Qt.NoPen)
        painter.setBrush(QtCore.Qt.darkGray)

        # Alternative Color when selected -------------------------------------
        if option.state & QtWidgets.QStyle.State_Selected:
            color = QtGui.QColor(self.color).lighter(200)
        else:
            color = QtGui.QColor(self.color)
        LOGGER.debug(f'using color: {color}')
        painter.setBrush(QtGui.QBrush(color))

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
        # label_rect = QtCore.QRectF(*self.get_center(),
        #                            *self._get_dimensions())
        text_option = QtGui.QTextOption()
        # text_option.setAlignment(QtCore.Qt.AlignCenter)
        text_option.setAlignment(Qt.AlignTop | Qt.AlignLeft)

        text_option.setWrapMode(QtGui.QTextOption.WrapAnywhere)
        painter.drawText(label_rect, self.label, text_option)
        splits = self.get_splits()
        if not splits:
            return
        # Draw split lines across the node to represent the limb's segments.
        splits_line_color = QtGui.QColor(QtCore.Qt.black)
        splits_line_color.setAlpha(128)
        for p1, p2 in splits:
            painter.setPen(QtGui.QPen(splits_line_color, 0))
            painter.drawLine(QPointF(*p1), QPointF(*p2))

        # # badges = self.get_badges()
        # badge_label = 'Fk1'
        # badge_rect = QtCore.QRect(*self.get_center(),
        #                           *self._get_badge_dimensions())
        # badge_label_rect = QtCore.QRect(*self.get_center(),
        #                                 *[(_ // 2) - (2 * GraphSettings.MARGIN)
        #                                   for _ in self._get_dimensions()])
        #
        # painter.drawRoundedRect(badge_rect,
        #                         *[_ // 2 for _ in self.corner_radii])
        # painter.drawText(badge_label_rect, badge_label, text_option)
