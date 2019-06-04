import logging
from qtpy import QtGui, QtWidgets, QtCore
from supa.tools.lib.py_tools.maya import lib

COLORS = (
    QtCore.Qt.red,
    QtCore.Qt.green,
    QtCore.Qt.blue,
)
RGB_COLORS = (
    (250, 128, 114),
    (144, 238, 144),
    (100, 149, 237),
)
SPACE = ' ' * 4
ALL_AXES = tuple(lib.ALL_AXES)
ALL_AXES_VEC = tuple(lib.ALL_AXES_VEC)


class AbstractAxisComboBox(QtWidgets.QComboBox):
    def __init__(self, parent=None):

        super(AbstractAxisComboBox, self).__init__(parent=parent)
        self.axes = []
        self.axes_vec = []
        self.colors = []

    def _axis_combo_box_current_index_changed(self, axis):
        logger = logging.getLogger(':')
        logger.setLevel(logging.INFO)
        logger.info(
            '{} -> {}'.format(self.get_axis_str(), self.get_axis_vec()))

    def fill(self):
        logger = logging.getLogger('fill')
        logger.setLevel(logging.INFO)

        logger.debug('self.axes: {}'.format(self.axes))
        logger.debug('self.axes_vec: {}'.format(self.axes_vec))
        logger.debug('self.colors: {}'.format(self.colors))

        for axis, color in zip(self.axes, self.colors):
            logger.debug('{}axis: {}'.format(SPACE, axis))
            logger.debug('{}color: {}'.format(SPACE, color))

            pixmap = QtGui.QPixmap(8, 5)
            q_color = QtGui.QColor(*color)
            pixmap.fill(q_color)
            logger.debug(pixmap)

            icon = QtGui.QIcon(pixmap)
            logger.debug(icon)

            self.addItem(icon, axis.upper())

        self.currentIndexChanged[unicode].connect(
            self._axis_combo_box_current_index_changed)

    def get_axis_str(self):
        return self.currentText()

    def get_axis_vec(self):
        index = self.axes.index(self.currentText().lower())
        return self.axes_vec[index]


class AxisComboBox(AbstractAxisComboBox):
    def __init__(self, parent=None):
        super(AxisComboBox, self).__init__(parent=parent)
        self.axes = ALL_AXES
        self.axes_vec = ALL_AXES_VEC
        self.colors = list(RGB_COLORS + RGB_COLORS)
        self.fill()


class OptionnalAxisComboBox(AbstractAxisComboBox):
    def __init__(self, parent=None):
        super(OptionnalAxisComboBox, self).__init__(parent=parent)
        self.axes = ['none'] + list(ALL_AXES)
        self.axes_vec = [()] + list(ALL_AXES_VEC)
        self.colors = list(((0, 0, 0),) + RGB_COLORS + RGB_COLORS)

        logger = logging.getLogger('__init__')
        logger.setLevel(logging.INFO)

        logger.debug('self.axes: {}'.format(self.axes))
        logger.debug('self.axes_vec: {}'.format(self.axes_vec))
        logger.debug('self.colors: {}'.format(self.colors))

        self.fill()


class ShapeDirectionComboBox(AxisComboBox):
    '''
        Shape Direction
    '''
    def __init__(self, parent=None):
        super(ShapeDirectionComboBox, self).__init__(parent=parent)

    def get(self):
        return self.get_axis_vec()
