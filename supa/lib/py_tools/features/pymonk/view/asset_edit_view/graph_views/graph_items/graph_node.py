from smks_core.logging import LOGGER
from qtpy import QtCore, QtGui, QtWidgets

from smks_core.rigging.pymonk.graph_settings import GraphSettings
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_items.abstract_graph_node import \
    AbstractGraphNode


class Node(AbstractGraphNode):
    """
    Typical Graph Node used in Pymonk Graph view. Can have Edges linking
    toward children nodes
    """
    Type = QtWidgets.QGraphicsItem.UserType + 1

    def __init__(self, graph_widget, label=None, *args, **kwargs):
        super(Node, self).__init__(graph_widget, *args, **kwargs)
        self._controller = None
        self._model = None
        self._edges = []  # should it be stored in the model instead?
        self._dimensions = (GraphSettings.GRID_UNIT, GraphSettings.GRID_UNIT)

        # Label
        self._label = label if label else 'new_node#'

        # Segments
        self.segments = 1

        # Size
        self.direction_x, self.direction_y = 1, 0

        # self.update_center()

        # Color
        self.color = QtCore.Qt.yellow

        self.graph = graph_widget

        self.setToolTip(self.label)

    @property
    def x_units(self):
        return max(self.segments * self.direction_x, 1)

    @property
    def y_units(self):
        return max(self.segments * self.direction_y, 1)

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
        assert isinstance(x_units, int), f'Expected int, got {type(x_units)}.'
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
        assert isinstance(y_units, int), f'Expected int, got {type(y_units)}.'
        return unit * y_units

    def get_label_center(self):
        return [_ + GraphSettings.MARGIN for _ in self.get_center()]

    def get_label_width(self):
        """
        Return a smaller width equal to: width - (2 * margin)
        :return: width subtracted by twice the margin value
        :rtype: int
        """
        label_width = self.get_width() - (GraphSettings.MARGIN * 2)
        LOGGER.debug(f'label_width: {label_width}')
        return label_width

    def get_label_height(self):
        """
        Return a smaller width equal to: height - (2 * margin)
        :return: height subtracted by twice the margin value
        :rtype: int
        """
        label_height = self.get_height() - (GraphSettings.MARGIN * 2)
        LOGGER.debug(f'label_height: {label_height}')
        return label_height

    def get_dimensions(self):
        """
        Return a couple of pixel values for both width and height.
        :return: return a tuple with (width, height)
        :rtype: (int, int)
        """
        width = self.get_width()
        height = self.get_height()
        LOGGER.debug(f'Returning dimensions: {width}, {height}')
        return width, height

    def get_center(self):
        """
        Get node's center coordinates based on it's width and height.
        :return: tuple of x and y coordinates of the node's center.
        :rtype: (int, int)
        """
        width, height = self.get_dimensions()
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
        if self.segments < 2:
            LOGGER.debug('Returning empty list...')
            return []
        center_x, center_y = self.get_center()
        width, height = self.get_dimensions()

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
        for i in range(self.segments):
            if i:
                split_points = []
                LOGGER.debug(f'self.direction_x: {self.direction_x}')
                LOGGER.debug(f'self.direction_y: {self.direction_y}')
                LOGGER.debug(f'self.x_units: {self.x_units}')
                LOGGER.debug(f'self.y_units: {self.y_units}')
                if self.direction_x:
                    for y in (min_y, max_y):
                        x = min_x + (GraphSettings.GRID_UNIT * i)
                        if x > width:
                            raise ValueError('x cannot be superior to width.')
                        split_points.append((x, y))
                elif self.direction_y:
                    for x in (min_x, max_x):
                        y = min_y + (GraphSettings.GRID_UNIT * i)
                        if y > height:
                            raise ValueError('y cannot be superior to height.')
                        split_points.append((x, y))
                else:
                    raise ValueError(
                        f'Expected a direction, got: {self.direction_x},'
                        f'{self.direction_y}')
                LOGGER.debug(f'appending: {split_points}')
                splits.append(split_points)
        return splits

    def get_label_dimensions(self):
        return self.get_label_width(), self.get_label_height()

    def set_direction(self, direction):
        assert len(direction) == 2, f'Expected a 2 components direction for x '\
                                    f'and y, got: {len(direction)}'
        assert all([isinstance(_, int) for _ in direction]), \
            f'expected integer for direction components, got: ' \
            f'{[type(_) for _ in direction]}.'
        abs_direction = [abs(_) for _ in direction]
        self.direction_x, self.direction_y = abs_direction
        self.dimensions = self.get_dimensions()

    @staticmethod
    def type():
        return Node.Type

    def boundingRect(self):
        return QtCore.QRectF(*self.get_center(), *self.get_dimensions())

    def set_segments(self, segments):
        self.segments = segments
        LOGGER.debug(f'segments are now: {self.segments}')

    @staticmethod
    def get_corners_radius():
        return GraphSettings.CORNER_RADIUS, GraphSettings.CORNER_RADIUS

    def paint(self, painter, option, widget):
        LOGGER.debug('painting...')
        LOGGER.debug(f'self.segments: {self.segments}')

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
        painter.drawRoundedRect(*self.get_center(), *self.get_dimensions(),
                                *self.get_corners_radius())

        label_rect = QtCore.QRectF(*self.get_label_center(),
                                   *self.get_label_dimensions())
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


