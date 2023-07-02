from smks_core.logging import LOGGER
from qtpy import QtCore, QtGui, QtWidgets

from smks_core.rigging.pymonk.settings.graph_settings import GraphSettings
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items._abstract_graph_node import AbstractGraphNode


class CustomPaintGraphNode(AbstractGraphNode):
    """
    Typical Graph Node used in Pymonk Graph view. Can have Edges linking
    toward children nodes
    """
    Type = QtWidgets.QGraphicsItem.UserType + 1

    def __init__(self, graph_widget, label=None, *args, **kwargs):
        super(CustomPaintGraphNode, self).__init__(graph_widget, label=label,
                                                   *args, **kwargs)
        self._dimensions = (GraphSettings.GRID_UNIT, GraphSettings.GRID_UNIT)
        self._missing_attributes = []
        self._segments = 1
        self._add_fk = 0
        self._add_ik = 0
        self._add_ribbon = 0
        self._direction_x = 1
        self._direction_y = 0

        self.corner_radii = (GraphSettings.CORNER_RADIUS,
                             GraphSettings.CORNER_RADIUS)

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
    def missing_attributes(self):
        return self._missing_attributes

    @property
    def options(self):
        return self._add_fk, self._add_ik, self._add_ribbon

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

    def _get_label_center(self):
        return [_ + GraphSettings.MARGIN for _ in self.get_center()]

    def _get_label_width(self):
        """
        Return a smaller width equal to: width - (2 * margin)
        :return: width subtracted by twice the margin value
        :rtype: int
        """
        label_width = self.get_width() - (GraphSettings.MARGIN * 2)
        LOGGER.debug(f'label_width: {label_width}')
        return label_width

    def _get_label_height(self):
        """
        Return a smaller width equal to: height - (2 * margin)
        :return: height subtracted by twice the margin value
        :rtype: int
        """
        label_height = self.get_height() - (GraphSettings.MARGIN * 2)
        LOGGER.debug(f'label_height: {label_height}')
        return label_height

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

    def _get_label_dimensions(self):
        return self._get_label_width(), self._get_label_height()

    def get_center(self):
        """
        Get node's center coordinates based on it's width and height.
        :return: tuple of x and y coordinates of the node's center.
        :rtype: (int, int)
        """
        width, height = self._get_dimensions()
        return width * -.5, height * -.5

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
        center_x, center_y = self.get_center()
        width, height = self._get_dimensions()

        LOGGER.debug(f'center: {center_x}, {center_y}')
        LOGGER.debug(f'dimensions: {width}, {height}')

        min_x = width * -.5
        max_x = width * .5
        min_y = height * -.5
        max_y = height * .5
        LOGGER.debug(f'min_x: {min_x}')
        LOGGER.debug(f'max_x: {max_x}')
        LOGGER.debug(f'min_y: {min_y}')
        LOGGER.debug(f'max_y: {max_y}')

        LOGGER.debug(f'self.direction_x: {self.direction_x}')
        LOGGER.debug(f'self.direction_y: {self.direction_y}')
        LOGGER.debug(f'self.x_units: {self.x_units}')
        LOGGER.debug(f'self.y_units: {self.y_units}')
        if self.x_units > 1:
            for i in range(self.x_units):
                x_split_points = []
                for y in (min_y, max_y):
                    x = min_x + (GraphSettings.GRID_UNIT * i + 1)
                    if x > width:
                        raise ValueError('x cannot be superior to width.')
                    x_split_points.append((x, y))
                LOGGER.debug(f'appending x_split_points: {x_split_points}')
                splits.append(x_split_points)
        if self.y_units > 1:
            for i in range(self.y_units):
                y_split_points = []
                for x in (min_x, max_x):
                    y = min_y + (GraphSettings.GRID_UNIT * i + 1)
                    if y > height:
                        raise ValueError('y cannot be superior to height.')
                    y_split_points.append((x, y))
                LOGGER.debug(f'appending y_split_points: {y_split_points}')
                splits.append(y_split_points)
        return splits

    @staticmethod
    def type():
        return CustomPaintGraphNode.Type

    def boundingRect(self):
        return QtCore.QRectF(*self.get_center(), *self._get_dimensions())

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
        font.setWeight(1000)
        painter.setFont(font)
        painter.drawRoundedRect(*self.get_center(), *self._get_dimensions(),
                                *self.corner_radii)

        label_rect = QtCore.QRectF(*self._get_label_center(),
                                   *self._get_label_dimensions())
        text_option = QtGui.QTextOption()
        text_option.setAlignment(QtCore.Qt.AlignCenter)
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
            painter.drawLine(QtCore.QPointF(*p1), QtCore.QPointF(*p2))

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
