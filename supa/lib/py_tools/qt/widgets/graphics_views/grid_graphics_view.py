from qtpy.QtCore import Qt, QPoint
from qtpy.QtGui import QColor
from qtpy.QtWidgets import QGraphicsLineItem

from smks_core.src.python.maths.constants import SIGNS
from supa.lib.py_tools.qt.widgets.graphics_views.sorted_graphics_view import (
    SortedGraphicsView)


class GridGraphicsView(SortedGraphicsView):
    """Custom graphics View with draw_landmarks method included."""

    GRID_SIZE = 10
    GRID_STEP = 10

    class ColorName:
        GREEN = 'green'
        BLUE = 'blue'
        RED = 'red'
        YELLOW = 'yellow'
        GREY = 'grey'

    COLORS = {ColorName.GREEN : Qt.darkGreen,
              ColorName.BLUE  : Qt.darkCyan,
              ColorName.RED   : '#a14107',
              ColorName.GREY  : 'dimgrey',
              ColorName.YELLOW: Qt.darkYellow}
    DEFAULT_COLOR = COLORS.get(ColorName.YELLOW)

    def __init__(self, scene, parent=None):
        super().__init__(scene, parent=parent)
        self.grid_width = self.GRID_SIZE * self.GRID_STEP
        self.grid_height = self.GRID_SIZE * self.GRID_STEP
        self.setMinimumSize(self.grid_width, self.grid_height)

    def draw_landmarks(self, grid_size=GRID_SIZE, grid_step=GRID_STEP):
        grid_size = grid_size * grid_step

        landmark_items = []

        # Draw Grid
        for i in range(grid_step, grid_size + grid_step, grid_step):
            for axis in [(1, 0), (0, 1)]:
                for direction in SIGNS:
                    value = i * direction
                    x_factor, y_factor = axis
                    x_coordinate = value * x_factor
                    y_coordinate = value * y_factor

                    limit = grid_size
                    color = self.COLORS.get(self.ColorName.GREY)
                    line_p1 = QPoint(x_coordinate - limit * y_factor,
                                     y_coordinate - limit * x_factor)
                    line_p2 = QPoint(x_coordinate + limit * y_factor,
                                     y_coordinate + limit * x_factor)
                    line = QGraphicsLineItem(line_p1.x(), line_p1.y(),
                                             line_p2.x(), line_p2.y())
                    line.setPen(QColor(color))
                    self.scene().addItem(line)
                    landmark_items.append(line)

        # Draw Landmarks
        for args in ((-1 * grid_size, 0, grid_size, 0),
                     (0, -1 * grid_size, 0, grid_size)):
            line = QGraphicsLineItem(*args)
            self.scene().addItem(line)
            landmark_items.append(line)
        return landmark_items
