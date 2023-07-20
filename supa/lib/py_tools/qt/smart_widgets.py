"""Smart Widgets."""
from smks_core.logging import LOGGER, SPACE
from datetime import datetime
from qtpy import QtCore, QtGui
from qtpy.QtWidgets import \
    QGraphicsItem, \
    QPushButton, \
    QSizePolicy, \
    QStyleOptionButton, \
    QStyle, \
    QGraphicsView, \
    QGraphicsLineItem
from . import utils
from six import string_types
from supa import resources
from supa.resources import MissingResourceError
from smks_core.utils.maya import display


class SmartIcon(QtGui.QIcon):
    """Smart Icon."""
    @staticmethod
    def get_icon_path(icon_name):
        """Get Icon File Path from given Name."""
        LOGGER.debug(f'icon_name: {icon_name} (type: {type(icon_name)})')
        if not icon_name:
            raise RuntimeError(
                'Cannot create a SmartIcon with an empty icon_name.')
        if icon_name[0] == '_':
            icon_name = icon_name[1:]
        icon_path = resources.get_icon_path_from_name(icon_name)
        return icon_path

    # def set_color(self, color):
    #     painter = QtGui.QPainter(self.base_pixmap)
    #     painter.setCompositionMode(QtGui.QPainter.CompositionMode_SourceIn)
    #     painter.fillRect(self.base_pixmap.rect(), color)
    #     painter.end()
    #     self.paint(painter, self.base_pixmap.rect())

    # def set_color(self, color):
    #     pixmap = QPixmap(self.path)
    #     mask = pixmap.createMaskFromColor(QColor('transparent'), Qt.MaskInColor)
    #     pixmap.fill(QColor(color))
    #     pixmap.setMask(mask)
    #     self.swap(QIcon(pixmap))

    def set_color(self, q_color=None, color_name=None):
        pixmap = self.base_pixmap
        mask = pixmap.createMaskFromColor(
            QtGui.QColor('transparent'), QtCore.Qt.MaskInColor)

        if q_color is None:
            q_color = QtGui.QColor(color_name)

        pixmap.fill(q_color)
        pixmap.setMask(mask)
        self.swap(QtGui.QIcon(pixmap))

    def __init__(self, icon_name, color=None, parent=None):
        """Constructor."""
        try:
            self.base_pixmap = QtGui.QPixmap(self.get_icon_path(icon_name))
            if not isinstance(icon_name, str):
                raise TypeError(f'Expected an icon_name of type str, '
                                f'got {type(icon_name)}.')
            path = self.get_icon_path(icon_name)
        except MissingResourceError:
            LOGGER.warning('Missing resource: {}'.format(icon_name))
            self.base_pixmap = None
            path = None

        super(SmartIcon, self).__init__(path, parent=parent)
        if color and self.base_pixmap:
            # painter = QtGui.QPainter(self.base_pixmap)
            # painter.setCompositionMode(QtGui.QPainter.CompositionMode_SourceIn)
            # painter.fillRect(self.base_pixmap.rect(), color)
            # painter.end()
            self.set_color(color_name=color)
        # self.pixmap(QtCore.QSize())


class SmartButton(QPushButton):
    """Smart Button."""

    def __init__(self, callback=None, icon=-1, label=-1, *args, **kwargs):
        """Constructor."""
        self._callback = None
        self._icon = icon
        self._label = label

        super(SmartButton, self).__init__(*args, **kwargs)
        LOGGER.debug('self: {}'.format(self))

        if callback:
            self.subscribe(callback)

    @property
    def callback(self):
        if not self._callback:
            raise ValueError('Expected a callback, got {}'.format(
                self._callback))
        return self._callback

    @property
    def nice_name(self):
        return utils.get_nice_name(self.callback)

    @property
    def valid_text(self):
        if self._label == -1:
            LOGGER.debug('label is set to auto (-1)')
            return self.nice_name
        elif isinstance(self._label, string_types):
            return self._label
        else:
            raise ValueError('Expected a label, got {}'.format(self._label))

    @property
    def valid_tooltip(self):
        return utils.get_tool_tip(self.callback)

    @property
    def valid_icon(self):
        if isinstance(self._icon, QtGui.QIcon):
            return self._icon
        elif self._icon == -1:
            LOGGER.debug('icon is set to auto (-1)')
            callback_name = self.callback.__name__
            if callback_name[0] == '_':
                callback_name = callback_name[1:]
            LOGGER.debug('Getting icon name from callback_name: {}'.format(
                callback_name))
            return SmartIcon(callback_name)
        else:
            raise ValueError('Expected an icon, got {}'.format(self._icon))

    def subscribe(self, callback):
        if not callable(callback):
            raise ValueError(f'Expected a callable function, got {callback}')
        LOGGER.debug(f'Subscribing to {self} with callback {callback}...')
        self._callback = callback

        if self._icon:
            self.setIcon(self.valid_icon)
        if self._label:
            self.setText(self.valid_text)
        if self.valid_tooltip:
            self.setToolTip(self.valid_tooltip)

        self.clicked.connect(self.callback)


class ExpandingButton(SmartButton):
    """Same as Smart Button but with Expanding Icon feature."""

    def __init__(self, callback=None, icon=None, label=-1, parent=None):
        """Constructor."""
        super(ExpandingButton, self).__init__(
            callback=callback, icon=icon, label=label, parent=parent)

        self.pad = 4     # padding between the icon and the button frame
        self.minSize = 8  # minimum size of the icon

        expand_policy = QSizePolicy.Expanding
        size_policy = QSizePolicy(expand_policy, expand_policy)
        self.setSizePolicy(size_policy)

    def paintEvent(self, event):
        """Redefine SubClassed event."""
        painter = QtGui.QPainter()
        painter.begin(self)

        # ---- get default style ----
        opt = QStyleOptionButton()
        self.initStyleOption(opt)

        # ---- scale icon to button size ----
        Rect = opt.rect

        h = Rect.height()
        w = Rect.width()
        iconSize = max(min(h, w) - 2 * self.pad, self.minSize)

        opt.iconSize = QtCore.QSize(iconSize, iconSize)

        # ---- draw button ----
        self.style().drawControl(QStyle.CE_PushButton, opt, painter, self)

        painter.end()


class SortableGraphicsItem(QGraphicsItem):
    """
    Subclassed QGraphicsItem with additional time stamp to help sorting a
    collection of them more conveniently.
    """
    Type = QGraphicsItem.UserType + 1

    def __init__(self, *args, **kwargs):
        super(SortableGraphicsItem, self).__init__(*args, **kwargs)
        self._timestamp = 0

    @property
    def timestamp(self):
        LOGGER.debug('self._timestamp: {}'.format(self._timestamp))
        return self._timestamp

    def itemChange(self, change, value):
        """
        Update the timestamp property every time this item gets selected with
        a timestamp integer composed by current:
        year-month-day-hour-minute-second-millisecond
        """
        LOGGER.debug("change '{}' value: {}".format(change, value))
        if change == QGraphicsItem.ItemSelectedHasChanged:
            LOGGER.debug("self '{}' has been selected {}".format(self, value))
            if value:
                now = datetime.now()
                current_time = int(now.strftime("%Y%m%H%M%S%f"))
                LOGGER.debug(current_time)
                if current_time > self._timestamp:
                    self._timestamp = current_time
                    LOGGER.debug('self.timestamp is now: {}'.format(
                        self._timestamp))
            else:
                self._timestamp = 0
        return QGraphicsItem.itemChange(self, change, value)


class SortedGraphicsView(QGraphicsView):
    """Custom graphics View with draw_landmarks method included."""

    def __init__(self, *args, **kwargs):
        super(SortedGraphicsView, self).__init__(*args, **kwargs)

    @property
    def sorted_selected_items(self):
        LOGGER.debug(
            '\n{}\nReturning sorted selected items...'.format('-' * 80))
        selected_items = self.scene().selectedItems()
        LOGGER.debug('{}{} items selected'.format(
            SPACE, len(selected_items)))
        sorted_items_dict = {}
        LOGGER.debug('sorted_items_dict:')
        for item in selected_items:
            item_type = type(item)
            if issubclass(item_type, SortableGraphicsItem):
                LOGGER.debug('{}- {}'.format(SPACE * 2, item))
                LOGGER.debug('{}item.timestamp: {}'.format(
                    SPACE * 3, item.timestamp))
                sorted_items_dict[item.timestamp] = item
            else:
                raise TypeError(
                    'type(item) {} is not a sub type of SortableGraphicsItem '
                    'and cannot be ordered.'.format(item_type))

        last_item = None
        sorted_selected_items = []
        for time in sorted(sorted_items_dict.keys()):
            item = sorted_items_dict.get(time)
            LOGGER.debug('{}- {}{}'.format(SPACE, time, item))
            if time:
                LOGGER.debug('{}Appending...'.format(SPACE * 2))
                sorted_selected_items.append(item)
            else:
                LOGGER.debug('{}Will be last...'.format(SPACE * 2))
                last_item = item
        if last_item:
            sorted_selected_items.append(last_item)

        LOGGER.debug('sorted_selected_items ({}):'.format(
            len(sorted_selected_items)))
        for item in sorted_selected_items:
            LOGGER.debug('{}- {}'.format(SPACE, item))

        LOGGER.debug('\n{}'.format('-' * 80))

        return sorted_selected_items


class GridGraphicsView(SortedGraphicsView):
    """Custom graphics View with draw_landmarks method included."""

    def __init__(self, *args, **kwargs):
        super(GridGraphicsView, self).__init__(*args, **kwargs)

    def draw_landmarks(self, grid_size=10, grid_step=10):
        grid_size = grid_size * grid_step

        LOGGER.debug("Grid Step is set to: {}".format(grid_step))
        LOGGER.debug("Grid Size is set to: {}".format(grid_size))

        landmark_items = []

        # Draw Grid
        grid_range = list(range(grid_step, grid_size + grid_step, grid_step))
        LOGGER.debug("Drawing scene grid...")
        for i in grid_range:
            for axis in [(1, 0), (0, 1)]:
                for direction in (1, -1):
                    value = i * direction
                    x_factor, y_factor = axis
                    x_coordinate = value * x_factor
                    y_coordinate = value * y_factor

                    for limit, color in \
                            [
                                (grid_size, 'dimgrey'),
                            ]:
                        line_p1 = QtCore.QPoint(
                            x_coordinate - limit * y_factor,
                            y_coordinate - limit * x_factor)
                        line_p2 = QtCore.QPoint(
                            x_coordinate + limit * y_factor,
                            y_coordinate + limit * x_factor)
                        line = QGraphicsLineItem(
                            line_p1.x(), line_p1.y(), line_p2.x(), line_p2.y())
                        line.setPen(QtGui.QColor(color))
                        self.scene().addItem(line)
                        landmark_items.append(line)

        # Draw Landmark
        LOGGER.debug("Drawing scene landmark...")
        # pen = QtGui.QPen(QtGui.QColor('black'))
        line_x = QGraphicsLineItem(-1 * grid_size, 0, grid_size, 0)
        line_y = QGraphicsLineItem(0, -1 * grid_size, 0, grid_size)

        self.scene().addItem(line_x)
        self.scene().addItem(line_y)

        landmark_items.append(line_x)
        landmark_items.append(line_y)

        return landmark_items


class IconWidget(QPushButton):
    def __init__(self, *args, **kwargs):
        super(IconWidget, self).__init__(*args, **kwargs)
        LOGGER.debug('New IconWidget {}'.format(self))

    def mousePressEvent(self, event):
        LOGGER.debug('event.type(): {}'.format(event.type()))
        display.message(str(self.toolTip()), time=1.0)

    def enterEvent(self, event):
        LOGGER.debug('event.type(): {}'.format(event.type()))
        self.setAttribute(QtCore.Qt.WA_UnderMouse, False)

    def leaveEvent(self, event):
        LOGGER.debug('event.type(): {}'.format(event.type()))
