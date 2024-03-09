"""Smart Widgets."""
import os
from datetime import datetime

from qtpy.QtCore import Qt, QSize, QPoint
from qtpy.QtGui import QPainter, QColor, QIcon, QPixmap
from qtpy.QtWidgets import QGraphicsView
from qtpy.QtWidgets import QGraphicsScene
from qtpy.QtWidgets import QGraphicsItem
from qtpy.QtWidgets import QGraphicsLineItem
from qtpy.QtWidgets import QPushButton
from qtpy.QtWidgets import QStyle
from qtpy.QtWidgets import QStyleOptionButton
from qtpy.QtWidgets import QSizePolicy
from qtpy.QtWidgets import QGraphicsPixmapItem
from smks_core.logging import LOGGER
from smks_core.utils.maya.display import display_hud_message
from smks_core.utils.python.math_tools import SIGNS

from supa.resources import get_icon_path_from_name
from supa.resources import MissingResourceError

from supa.lib.py_tools.qt.utils import get_nice_name, get_tool_tip


class SmartIcon(QIcon):
    """Smart Icon."""
    @staticmethod
    def get_icon_path(icon_name):
        """Get Icon File Path from given Name."""
        assert icon_name, f'Expected an icon name, got: {icon_name}.'
        if icon_name[0] == '_':
            icon_name = icon_name[1:]
        icon_path = get_icon_path_from_name(icon_name)
        return icon_path

    def set_color(self, q_color=None, color_name=None):
        pixmap = self.base_pixmap
        mask = pixmap.createMaskFromColor(QColor('transparent'), Qt.MaskInColor)

        if q_color is None:
            q_color = QColor(color_name)

        pixmap.fill(q_color)
        pixmap.setMask(mask)
        self.swap(QIcon(pixmap))

    def __init__(self, icon_name, color=None, parent=None):
        """Constructor."""
        try:
            self.base_pixmap = QPixmap(self.get_icon_path(icon_name))
            if not isinstance(icon_name, str):
                raise TypeError(f'Expected an icon_name of type str, '
                                f'got {type(icon_name)}.')
            path = self.get_icon_path(icon_name)
        except MissingResourceError:
            LOGGER.warning(f'Missing resource: {icon_name}')
            self.base_pixmap = None
            path = None

        super().__init__(path, parent=parent)
        if color and self.base_pixmap:
            self.set_color(color_name=color)


class SmartButton(QPushButton):
    """Smart Button."""

    def __init__(self, callback=None, icon=-1, label=-1, *args, **kwargs):
        """
        Constructor
        Args:
            callback: optional callback to connect to the clicked event
            icon: set to -1 for auto
            label: set to -1 for auto
            *args:
            **kwargs:
        """
        self._callback = None
        self._icon = icon
        self._label = label

        super().__init__(*args, **kwargs)

        if callback:
            self.subscribe(callback)

    @property
    def callback(self):
        if not self._callback:
            raise ValueError(f'Expected a callback, got {self._callback}')
        return self._callback

    @property
    def nice_name(self):
        return get_nice_name(self.callback)

    @property
    def valid_text(self):
        if self._label == -1:
            return self.nice_name
        elif isinstance(self._label, str):
            return self._label
        else:
            raise ValueError(f'Expected a label, got {self._label}')

    @property
    def valid_tooltip(self):
        return get_tool_tip(self.callback)

    @property
    def valid_icon(self):
        if isinstance(self._icon, QIcon):
            return self._icon
        elif self._icon == -1:
            callback_name = self.callback.__name__
            if callback_name[0] == '_':
                callback_name = callback_name[1:]
            return SmartIcon(callback_name)
        else:
            raise ValueError(f'Expected an icon, got {self._icon}')

    def enable_icon(self):
        if self._icon:
            self.setIcon(self.valid_icon)

    def enable_label(self):
        if self._label:
            self.setText(self.valid_text)

    def enable_tooltip(self):
        if self.valid_tooltip:
            self.setToolTip(self.valid_tooltip)

    def subscribe(self, callback):
        if not callable(callback):
            raise ValueError(f'Expected a callable function, got {callback}')
        self._callback = callback

        self.enable_icon()
        self.enable_label()
        self.enable_tooltip()

        self.clicked.connect(self.callback)


class ExpandingButton(SmartButton):
    """Same as Smart Button but with Expanding Icon feature."""

    def __init__(self, callback=None, icon=None, label=-1, parent=None):
        """Constructor."""
        super().__init__(callback=callback, icon=icon,
                                              label=label, parent=parent)

        self.pad = 4     # padding between the icon and the button frame
        self.minSize = 8  # minimum size of the icon

        expand_policy = QSizePolicy.Expanding
        size_policy = QSizePolicy(expand_policy, expand_policy)
        self.setSizePolicy(size_policy)

    def paintEvent(self, event):
        """Redefine SubClassed event."""
        painter = QPainter()
        painter.begin(self)

        # ---- get default style ----
        opt = QStyleOptionButton()
        self.initStyleOption(opt)

        # ---- scale icon to button size ----
        Rect = opt.rect

        h = Rect.height()
        w = Rect.width()
        iconSize = max(min(h, w) - 2 * self.pad, self.minSize)

        opt.iconSize = QSize(iconSize, iconSize)

        # ---- draw button ----
        self.style().drawControl(QStyle.CE_PushButton, opt, painter, self)

        painter.end()


class SortableGraphicsItem(QGraphicsItem):
    """
    Subclassed QGraphicsItem with additional time stamp to help sorting a
    collection of them by creation time, more conveniently.
    """
    Type = QGraphicsItem.UserType + 1

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._timestamp = 0

    @property
    def timestamp(self):
        return self._timestamp

    def itemChange(self, change, value):
        """
        Update the timestamp property every time this item gets selected with
        a timestamp integer composed by current:
        year-month-day-hour-minute-second-millisecond
        """
        if change == QGraphicsItem.ItemSelectedHasChanged:
            if value:
                now = datetime.now()
                current_time = int(now.strftime("%Y%m%H%M%S%f"))
                if current_time > self._timestamp:
                    self._timestamp = current_time
            else:
                self._timestamp = 0
        return QGraphicsItem.itemChange(self, change, value)


class SortableGraphicsPixmapItem(QGraphicsPixmapItem):
    """
    Subclassed QGraphicsItem with additional time stamp to help sorting a
    collection of them by creation time, more conveniently.
    """
    Type = QGraphicsItem.UserType + 1

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._timestamp = 0

    @property
    def timestamp(self):
        return self._timestamp

    def itemChange(self, change, value):
        """
        Update the timestamp property every time this item gets selected with
        a timestamp integer composed by current:
        year-month-day-hour-minute-second-millisecond
        """
        if change == QGraphicsItem.ItemSelectedHasChanged:
            if value:
                now = datetime.now()
                current_time = int(now.strftime("%Y%m%H%M%S%f"))
                if current_time > self._timestamp:
                    self._timestamp = current_time
            else:
                self._timestamp = 0
        return QGraphicsItem.itemChange(self, change, value)


class SmartGraphicsView(QGraphicsView):
    """
    A custom QGraphicsView with smart features.

    This class extends the QGraphicsView to provide additional functionality:

    - It automatically sets the `QPainter.Antialiasing` render hint to enable
    antialiasing, resulting in smoother graphics.
    - It sets a new QGraphicsScene upon initialization to enable easy addition
    of QGraphicsItems.
    - It provides a convenient method, `fit_view()`, to automatically adjust the
    view to fit the scene contents with the aspect ratio maintained.
    - It handles the `wheelEvent()` to enable smooth zooming in and out with the
    mouse wheel.

    Usage:
    1. Create an instance of SmartGraphicsView.
    2. Add QGraphicsItems to the scene using `self.scene().addItem(item)`.
    3. Call `fit_view()` to adjust the view to fit the scene contents.
    4. Zoom in and out using the mouse wheel.

    Example:
    ```
    view = SmartGraphicsView()
    view.scene().addItem(item)
    view.fit_view()
    ```

    Methods:
    - fit_view(): Adjusts the view to fit the scene contents while maintaining
    the aspect ratio.
    - wheelEvent(event): Handles the mouse wheel event for smooth zooming.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setRenderHint(QPainter.Antialiasing)
        self.setScene(QGraphicsScene())

    def fit_view(self):
        self.fitInView(self.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)

    def wheelEvent(self, event):
        delta = event.angleDelta().y() / 120
        factor = 1.1 ** delta
        self.scale(factor, factor)


class SortedGraphicsView(SmartGraphicsView):
    """Custom graphics View with draw_landmarks method included."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def sorted_selected_items(self):
        selected_items = self.scene().selectedItems()
        sorted_items_dict = {}
        for item in selected_items:
            item_type = type(item)
            if issubclass(item_type, (SortableGraphicsItem,
                                      SortableGraphicsPixmapItem)):
                sorted_items_dict[item.timestamp] = item
            else:
                raise TypeError(f'type(item) {item_type} is not a sub type of '
                                f'SortableGraphicsItem and cannot be ordered.')

        last_item = None
        sorted_selected_items = []
        for time in sorted(sorted_items_dict.keys()):
            item = sorted_items_dict.get(time)
            if time:
                sorted_selected_items.append(item)
            else:
                last_item = item
        if last_item:
            sorted_selected_items.append(last_item)

        return sorted_selected_items


class MovablePixmapItem(SortableGraphicsPixmapItem):
    def __init__(self, pixmap):
        super().__init__(pixmap)
        self.setFlag(QGraphicsPixmapItem.ItemIsMovable)

    # Override the mousePressEvent to customize behavior
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.setFlag(QGraphicsPixmapItem.ItemIsMovable,
                         True)  # Disable moving temporarily
            super().mousePressEvent(event)

    # Override the mouseReleaseEvent to reset behavior
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.setFlag(QGraphicsPixmapItem.ItemIsMovable,
                         False)  # Enable moving
            super().mouseReleaseEvent(event)


# class MovableScalablePixmapItem(MovablePixmapItem):
#     def __init__(self, pixmap):
#         super().__init__(pixmap)
#         self.setFlag(QGraphicsPixmapItem.ItemIsMovable)
#         self.setFlag(QGraphicsPixmapItem.ItemIsSelectable)
#         self.setFlag(QGraphicsPixmapItem.ItemSendsGeometryChanges)
#
#     # Override itemChange to handle scaling
#     def itemChange(self, change, value):
#         if change == QGraphicsPixmapItem.ItemScaleChange and self.isSelected():
#             return value * 1.01  # Increase scale by 1% when selected
#         return super().itemChange(change, value)


class MovableScalablePixmapItem(MovablePixmapItem):
    def __init__(self, pixmap):
        super().__init__(pixmap)
        self.setFlag(QGraphicsPixmapItem.ItemIsMovable)
        self.setFlag(QGraphicsPixmapItem.ItemIsSelectable)
        self.setFlag(QGraphicsPixmapItem.ItemSendsGeometryChanges)

        # Store the original size for scaling calculations
        self.original_size = self.boundingRect().size()

    # Override itemChange to handle scaling and resizing
    def itemChange(self, change, value):
        if change == QGraphicsPixmapItem.ItemScaleChange and self.isSelected():
            return value * 1.01  # Increase scale by 1% when selected

        if change == QGraphicsPixmapItem.ItemPositionChange and self.isSelected():
            # Calculate the new size based on the position change
            new_size = self.original_size * self.scale()
            self.prepareGeometryChange()  # Notify the scene of the change
            # self.setRect(self.sceneBoundingRect().x(),
            #              self.sceneBoundingRect().y(),
            #              new_size.width(), new_size.height())

        return super().itemChange(change, value)


class GridGraphicsView(SortedGraphicsView):
    """Custom graphics View with draw_landmarks method included."""

    GRID_SIZE = 10
    GRID_STEP = 10

    class ColorNames:
        GREEN = 'green'
        BLUE = 'blue'
        RED = 'red'
        YELLOW = 'yellow'
        GREY = 'grey'

    COLORS = {ColorNames.GREEN: Qt.darkGreen,
              ColorNames.BLUE: Qt.darkCyan,
              ColorNames.RED: '#a14107',
              ColorNames.GREY: 'dimgrey',
              ColorNames.YELLOW: Qt.darkYellow}
    DEFAULT_COLOR = COLORS.get(ColorNames.YELLOW)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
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
                    color = self.COLORS.get(self.ColorNames.GREY)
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


class IconWidget(QPushButton):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def mousePressEvent(self, event):
        display_hud_message(str(self.toolTip()), time=1.0)

    def enterEvent(self, event):
        self.setAttribute(Qt.WA_UnderMouse, False)
