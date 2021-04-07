import logging
from qtpy import QtGui, QtWidgets, QtCore
from smks_core.utils.maya import lib
from smks_core.rigging import shapes_lib_manager, lib as rig_lib
from smks_core.rigging import naming, naming_conventions
from . import smart_widgets as sw

SPACE = ' ' * 4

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
AXES_VEC = tuple(lib.AXES_VEC)
ALL_AXES_VEC = tuple(lib.ALL_AXES_VEC)
MIRROR_PLANES = tuple(lib.MIRROR_PLANES)


class AbstractComboBox(QtWidgets.QComboBox):
    def __init__(self, *args, **kwargs):
        super(AbstractComboBox, self).__init__(*args, **kwargs)
        self.items = []

    def get(self):
        value = self.items[self.currentIndex()]
        if value == 'none':
            return None
        else:
            return value

    def initialize(self, index=None):
        if not self.items:
            return None

        if index is None:
            index = 0
        logging.debug('Initializing {}...'.format(__name__))
        logging.debug('{}Setting current index to: {}'.format(SPACE, index))
        self.setCurrentIndex(index)
        value = self.get()
        logging.debug('{}Returning value: {}'.format(SPACE * 2, value))
        return value


#     _
#    / \   __  _____  ___
#   / _ \  \ \/ / _ \/ __|
#  / ___ \  >  <  __/\__ \
# /_/   \_\/_/\_\___||___/

class AbstractAxisComboBox(AbstractComboBox):
    def __init__(self, *args, **kwargs):

        super(AbstractAxisComboBox, self).__init__(*args, **kwargs)
        self.axes = []
        self.axes_vec = []
        self.colors = []

    def _axis_combo_box_current_index_changed(self, axis):
        logging.debug(
            '{} -> {}'.format(self.get_axis_str(), self.get_axis_vec()))

    def fill(self):
        logging.debug('self.axes: {}'.format(self.axes))
        logging.debug('self.axes_vec: {}'.format(self.axes_vec))
        logging.debug('self.colors: {}'.format(self.colors))

        self.items = list(self.axes)

        for item, color in zip(self.items, self.colors):
            logging.debug('{}item: {}'.format(SPACE, item))
            logging.debug('{}color: {}'.format(SPACE, color))

            pixmap = QtGui.QPixmap(8, 5)
            q_color = QtGui.QColor(*color)
            pixmap.fill(q_color)
            logging.debug(pixmap)

            icon = QtGui.QIcon(pixmap)
            logging.debug(icon)

            self.addItem(icon, item.upper())

        self.currentIndexChanged[unicode].connect(
            self._axis_combo_box_current_index_changed)

    def get_axis_str(self):
        return self.currentText()

    def get_axis_vec(self):
        index = self.axes.index(self.currentText().lower())
        return self.axes_vec[index]


class AxisComboBox(AbstractAxisComboBox):
    def __init__(self, *args, **kwargs):
        super(AxisComboBox, self).__init__(*args, **kwargs)
        self.axes = ALL_AXES
        self.axes_vec = ALL_AXES_VEC
        self.colors = list(RGB_COLORS + RGB_COLORS)
        self.fill()


class OptionnalAxisComboBox(AbstractAxisComboBox):
    def __init__(self, *args, **kwargs):
        super(OptionnalAxisComboBox, self).__init__(*args, **kwargs)
        self.axes = ['none'] + list(ALL_AXES)
        self.axes_vec = [()] + list(ALL_AXES_VEC)
        self.colors = list(((0, 0, 0),) + RGB_COLORS + RGB_COLORS)

        logging.debug('self.axes: {}'.format(self.axes))
        logging.debug('self.axes_vec: {}'.format(self.axes_vec))
        logging.debug('self.colors: {}'.format(self.colors))

        self.fill()


class MirrorPlaneComboBox(AbstractAxisComboBox):
    def __init__(self, *args, **kwargs):
        super(MirrorPlaneComboBox, self).__init__(*args, **kwargs)
        self.axes = ['none'] + list(MIRROR_PLANES)
        self.axes_vec = [None] + list(AXES_VEC)
        self.colors = list(((0, 0, 0),) + RGB_COLORS)

        logging.debug('#' * 80)
        logging.debug('self.axes: {}'.format(self.axes))
        logging.debug('self.axes_vec: {}'.format(self.axes_vec))
        logging.debug('self.colors: {}'.format(self.colors))
        logging.debug('#' * 80)
        self.fill()

    def get(self):
        return self.get_axis_vec()


class ShapeDirectionComboBox(AxisComboBox):
    """Direction."""
    def __init__(self, *args, **kwargs):
        super(ShapeDirectionComboBox, self).__init__(*args, **kwargs)

    def get(self):
        return self.get_axis_vec()


#  _____
# |_   _|   _ _ __   ___  ___
#   | || | | | '_ \ / _ \/ __|
#   | || |_| | |_) |  __/\__ \
#   |_| \__, | .__/ \___||___/
#       |___/|_|
class TypeComboBox(AbstractComboBox):
    @staticmethod
    def get_icon(_type):
        return sw.SmartIcon(_type)

    def __init__(self, parent=None):
        super(TypeComboBox, self).__init__(parent=parent)
        self.types = []

    def fill(self):
        self.items = list(self.types)
        for item in self.items:
            self.addItem(self.get_icon(item), item.capitalize())


class TransformTypeComboBox(TypeComboBox):
    """Transform Type"""
    def __init__(self, parent=None):
        super(TransformTypeComboBox, self).__init__(parent=parent)
        self.types = list(lib.TRANSFORM_TYPES)
        self.types.insert(0, 'none')
        self.fill()


class ShapeTypeComboBox(TypeComboBox):
    """Shape Type"""
    def __init__(self, parent=None):
        super(ShapeTypeComboBox, self).__init__(parent=parent)
        self.types = list(lib.SHAPE_TYPES)
        self.types.insert(0, 'none')
        self.fill()


class ShapePresetComboBox(TypeComboBox):
    """Shape Preset"""
    @staticmethod
    def get_icon(_type):
        return sw.SmartIcon(_type)

    def __init__(self, parent=None):
        super(ShapePresetComboBox, self).__init__(parent=parent)
        self.types = shapes_lib_manager.get_ordered_shapes_list(
            rig_lib.DEFAULT_CONTROLLER)
        self.fill()

    def get(self):
        logging.debug(self.types)
        value = self.currentText()
        logging.debug(value)
        return value


class RigModeComboBox(TypeComboBox):
    """Rig Mode"""
    def __init__(self, parent=None):
        super(RigModeComboBox, self).__init__(parent=parent)
        self.types = list(rig_lib.RIG_MODES)
        self.types.insert(0, 'none')
        self.fill()


class NamingConventionComboBox(TypeComboBox):
    """Naming Convention"""
    def __init__(self, *args, **kwargs):
        super(NamingConventionComboBox, self).__init__(*args, **kwargs)
        # self.types = naming_conventions.get_convention_names()
        self.types = naming.get_convention_names()
        self.conventions = naming.get_conventions()
        self.fill()
        self.setCurrentIndex(0)

    @staticmethod
    def get_icon(_type):
        kwargs = {'color': 'yellow'} if _type == 'supamonks' else {}
        return sw.SmartIcon(_type, **kwargs)

    def get(self):
        index = self.currentIndex()
        return_value = self.conventions[index]

        logging.debug('checking returned naming convention...')
        check = naming.check_convention(return_value)
        logging.debug('check: {}'.format(check))

        return return_value


class SidesComboBox(AbstractComboBox):
    @staticmethod
    def get_icon(side):
        return sw.SmartIcon(side)

    def __init__(self, *args, **kwargs):
        super(SidesComboBox, self).__init__(*args, **kwargs)
        # self.sides = naming_conventions.NamingConvention().sides
        # self.sides = naming_conventions.get_sides()
        self.sides = naming.get_sides()
        logging.debug('self.sides: {}'.format(self.sides))
        self.fill()

    def fill(self):
        # sides = filter(None, self.sides.keys())
        # sides.insert(0, 'None')
        # logging.info('sides: {}'.format(sides))
        for side in self.sides:
            logging.debug('Adding item: {}'.format(side))
            if side is None:
                self.addItem(self.get_icon('None'), 'None')
            else:
                self.addItem(self.get_icon(side), side.capitalize())

    def get(self):
        if self.currentText() == 'None':
            return None
        else:
            return self.currentText().lower()


class DisplayTypeComboBox(TypeComboBox):
    """Rig Mode"""
    @staticmethod
    def get_icon(_type):
        return sw.SmartIcon('{}_display'.format(_type.lower()))

    def __init__(self, parent=None):
        super(DisplayTypeComboBox, self).__init__(parent=parent)
        self.types = list(lib.DISPLAY_TYPES)
        self.fill()

    def get(self):
        logging.debug(self.types)
        # return self.types.get(self.currentText())
        # value = self.currentText()
        value = self.currentIndex()
        logging.debug(value)
        return value
