"""Smart Widgets."""
from smks_core.logging import LOGGER, SPACE
from datetime import datetime
from qtpy import QtCore, QtGui, QtWidgets
from . import utils
from supa.lib.ressources import ressources_manager
from smks_core.utils.maya import display


class SmartIcon(QtGui.QIcon):
    """Smart Icon."""
    @staticmethod
    def get_icon_path(icon_name):
        """Get Icon File Path from given Name."""
        if not icon_name:
            raise RuntimeError(
                'Cannot create a SmartIcon with an empty icon_name.')
        if icon_name[0] == '_':
            icon_name = icon_name[1:]
        icon_path = ressources_manager.get_icon_path(icon_name)
        return icon_path

    def set_color(self, color):
        painter = QtGui.QPainter(self.base_pixmap)
        painter.setCompositionMode(QtGui.QPainter.CompositionMode_SourceIn)
        painter.fillRect(self.base_pixmap.rect(), color)
        painter.end()
        self.paint(painter, self.base_pixmap.rect())

    def __init__(self, icon_name, color=None, parent=None):
        """Constructor."""
        self.base_pixmap = QtGui.QPixmap(self.get_icon_path(icon_name))
        if color:
            painter = QtGui.QPainter(self.base_pixmap)
            painter.setCompositionMode(QtGui.QPainter.CompositionMode_SourceIn)
            painter.fillRect(self.base_pixmap.rect(), color)
            painter.end()
        super(SmartIcon, self).__init__(self.base_pixmap, parent=parent)
        self.pixmap(QtCore.QSize())


class SmartButton(QtWidgets.QPushButton):
    """Smart Button."""

    def __init__(
            self,
            callback,
            icon=-1,
            label=-1,
            *args, **kwargs):
        """Constructor."""
        if not isinstance(callback, str):
            nice_name = utils.get_nice_name(callback)
            LOGGER.debug('nice_name: {}'.format(nice_name))

            LOGGER.debug('icon: {}'.format(icon))
            if icon == -1:
                LOGGER.debug('icon is set to auto (-1)')
                icon = SmartIcon(callback.__name__)
                LOGGER.debug('icon: {}'.format(icon))

            if isinstance(icon, QtGui.QIcon):
                kwargs['icon'] = icon
                if label:
                    if label == -1:
                        LOGGER.debug('label is set to auto (-1)')
                        kwargs['text'] = nice_name
                    elif str(label):
                        kwargs['text'] = str(label)
                    else:
                        raise TypeError(
                            'Unrecognized label format: {} ({})'.format(
                                label, type(label)))
            else:
                kwargs['text'] = nice_name

        LOGGER.debug('*args: {}'.format(args))
        LOGGER.debug('**kwargs: {}'.format(kwargs))
        super(SmartButton, self).__init__(*args, **kwargs)
        LOGGER.debug('self: {}'.format(self))

        if not isinstance(callback, str):
            tool_tip = utils.get_tool_tip(callback)
            LOGGER.debug(
                'tool_tip: {} (type: {})'.format(tool_tip, type(tool_tip)))
            LOGGER.debug('self.parent: {}'.format(self.parent()))
            LOGGER.debug('setting tooltip on : {} ...'.format(self))
            self.setToolTip(tool_tip)
            LOGGER.debug('toolTip is now: {} ...'.format(self.toolTip()))

        self.clicked.connect(callback)


class ExpandingButton(SmartButton):
    """Same as Smart Button but with Expanding Icon feature."""

    def __init__(self, callback, icon=None, label=True, parent=None):
        """Constructor."""
        super(ExpandingButton, self).__init__(
            callback=callback, icon=icon, label=label, parent=parent)

        self.pad = 4     # padding between the icon and the button frame
        self.minSize = 8  # minimum size of the icon

        expand_policy = QtWidgets.QSizePolicy.Expanding
        size_policy = QtWidgets.QSizePolicy(expand_policy, expand_policy)
        self.setSizePolicy(size_policy)

    def paintEvent(self, event):
        """Redefine SubClassed event."""
        painter = QtGui.QPainter()
        painter.begin(self)

        # ---- get default style ----
        opt = QtWidgets.QStyleOptionButton()
        self.initStyleOption(opt)

        # ---- scale icon to button size ----
        Rect = opt.rect

        h = Rect.height()
        w = Rect.width()
        iconSize = max(min(h, w) - 2 * self.pad, self.minSize)

        opt.iconSize = QtCore.QSize(iconSize, iconSize)

        # ---- draw button ----
        self.style().drawControl(
            QtWidgets.QStyle.CE_PushButton, opt, painter, self)

        painter.end()


class SortableGraphicsItem(QtWidgets.QGraphicsItem):
    Type = QtWidgets.QGraphicsItem.UserType + 1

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
        if change == QtWidgets.QGraphicsItem.ItemSelectedHasChanged:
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
        return QtWidgets.QGraphicsItem.itemChange(self, change, value)


class GridGraphicsView(QtWidgets.QGraphicsView):
    """Custom graphics View with draw_landmarks method included."""

    def __init__(self, *args, **kwargs):
        super(GridGraphicsView, self).__init__(*args, **kwargs)

    def draw_landmarks(self, grid_size=10, grid_step=10):
        grid_size = grid_size * grid_step

        LOGGER.debug("Grid Step is set to: {}".format(grid_step))
        LOGGER.debug("Grid Size is set to: {}".format(grid_size))

        landmark_items = []

        # Draw Grid
        grid_range = range(
            grid_step, grid_size + grid_step, grid_step)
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
                        line = QtWidgets.QGraphicsLineItem(
                            line_p1.x(), line_p1.y(), line_p2.x(), line_p2.y())
                        line.setPen(QtGui.QColor(color))
                        self.scene().addItem(line)
                        landmark_items.append(line)

        # Draw Landmark
        LOGGER.debug("Drawing scene landmark...")
        # pen = QtGui.QPen(QtGui.QColor('black'))
        line_x = QtWidgets.QGraphicsLineItem(-1 * grid_size, 0, grid_size, 0)
        line_y = QtWidgets.QGraphicsLineItem(0, -1 * grid_size, 0, grid_size)

        self.scene().addItem(line_x)
        self.scene().addItem(line_y)

        landmark_items.append(line_x)
        landmark_items.append(line_y)

        return landmark_items


class SortedGraphicsView(QtWidgets.QGraphicsView):
    """Custom graphics View with draw_landmarks method included."""

    def __init__(self, *args, **kwargs):
        super(SortedGraphicsView, self).__init__(*args, **kwargs)
        self._sorted_selected_items = []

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
        self._sorted_selected_items = []
        for time in sorted(sorted_items_dict.keys()):
            item = sorted_items_dict.get(time)
            LOGGER.debug('{}- {}{}'.format(SPACE, time, item))
            if time:
                LOGGER.debug('{}Appending...'.format(SPACE * 2))
                self._sorted_selected_items.append(item)
            else:
                LOGGER.debug('{}Will be last...'.format(SPACE * 2))
                last_item = item
        if last_item:
            self._sorted_selected_items.append(last_item)

        LOGGER.debug('sorted_selected_items ({}):'.format(
            len(self._sorted_selected_items)))
        for item in self._sorted_selected_items:
            LOGGER.debug('{}- {}'.format(SPACE, item))

        LOGGER.debug('\n{}'.format('-' * 80))

        return self._sorted_selected_items


class IconWidget(QtWidgets.QPushButton):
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
