from smks_core.logging import LOGGER, SPACE
from qtpy import QtGui, QtWidgets, QtCore
from smks_core import naming_conventions
from smks_core.utils.maya import ALL_AXES, ALL_AXES_VEC, MIRROR_PLANES, \
    DISPLAY_TYPES
from smks_core.utils.maya import AXES_VEC, SHAPE_TYPES, TRANSFORM_TYPES
from smks_core.rigging import DEFAULT_CONTROLLER, RIG_MODES
from smks_core.rigging import shapes_lib
from smks_core.utils.maya.axes import get_axis_from_vector, ALL_AXES_2D, \
    ALL_AXES_VEC_2D, get_axis_from_vector_2d
from . import smart_widgets as sw
from smks_core.utils.python.properties import ctrl_property


COLORS = (
    QtCore.Qt.red,
    QtCore.Qt.green,
    QtCore.Qt.blue,
)

RG_COLORS = (
    (250, 128, 114),
    (144, 238, 144),
)
RGB_COLORS = list(RG_COLORS)
RGB_COLORS.append((100, 149, 237))
RGB_COLORS = tuple(RGB_COLORS)

ALL_AXES = tuple(ALL_AXES)
AXES_VEC = tuple(AXES_VEC)
ALL_AXES_VEC = tuple(ALL_AXES_VEC)
MIRROR_PLANES = tuple(MIRROR_PLANES)


class AbstractComboBox(QtWidgets.QComboBox):
    def __init__(self, *args, **kwargs):
        super(AbstractComboBox, self).__init__(*args, **kwargs)
        self._controller = None
        self.items = []

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller

    # def get(self):
    #     value = self.items[self.currentIndex()]
    #     if value == 'none':
    #         return None
    #     else:
    #         return value

    def initialize(self, index=None):
        if not self.items:
            return None

        if index is None:
            index = 0
        LOGGER.debug('Initializing {}...'.format(__name__))
        LOGGER.debug('{}Setting current index to: {}'.format(SPACE, index))
        self.setCurrentIndex(index)
        value = self.get()
        LOGGER.debug('{}Returning value: {}'.format(SPACE * 2, value))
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
        LOGGER.debug(
            '{} -> {}'.format(self.get_axis_str(), self.get_axis_vec()))

    def set_items(self):
        LOGGER.debug('self.axes: {}'.format(self.axes))
        LOGGER.debug('self.axes_vec: {}'.format(self.axes_vec))
        LOGGER.debug('self.colors: {}'.format(self.colors))

        self.items = list(self.axes)

        for item, color in zip(self.items, self.colors):
            LOGGER.debug('{}item: {}'.format(SPACE, item))
            LOGGER.debug('{}color: {}'.format(SPACE, color))

            pixmap = QtGui.QPixmap(8, 5)
            q_color = QtGui.QColor(*color)
            pixmap.fill(q_color)
            LOGGER.debug(pixmap)

            icon = QtGui.QIcon(pixmap)
            LOGGER.debug(icon)

            self.addItem(icon, item.upper())

        self.currentIndexChanged[str].connect(
            self._axis_combo_box_current_index_changed)

    def get_axis_str(self):
        return self.currentText()

    def get_axis_vec(self):
        index = self.axes.index(self.currentText().lower())
        return self.axes_vec[index]

    def set_current_axis(self, axis_vector):
        """
        Set self.currentText from given vector axis ([1, 0, 0] -> 'x')
        :param axis_vector: 3D vector
        :type axis_vector: tuple, list
        """
        LOGGER.debug(f'axis_vector: {axis_vector}')
        axis_from_vector = get_axis_from_vector(axis_vector)
        LOGGER.debug(f'axis_from_vector: {axis_from_vector}')
        self.setCurrentText(axis_from_vector.upper())


class AxisComboBox(AbstractAxisComboBox):
    def __init__(self, *args, **kwargs):
        super(AxisComboBox, self).__init__(*args, **kwargs)
        self.axes = ALL_AXES
        self.axes_vec = ALL_AXES_VEC
        self.colors = list(RGB_COLORS + RGB_COLORS)
        self.set_items()


class Axis2DComboBox(AbstractAxisComboBox):
    def __init__(self, *args, **kwargs):
        super(Axis2DComboBox, self).__init__(*args, **kwargs)
        self.axes = ALL_AXES_2D
        self.axes_vec = ALL_AXES_VEC_2D
        self.colors = RG_COLORS * 2
        self.set_items()

    def set_current_axis(self, axis_vector):
        """
        Set self.currentText from given vector axis ([1, 0] -> 'x')
        :param axis_vector: 3D vector
        :type axis_vector: tuple, list
        """
        LOGGER.debug(f'axis_vector: {axis_vector}')
        axis_from_vector = get_axis_from_vector_2d(axis_vector)
        LOGGER.debug(f'axis_from_vector: {axis_from_vector}')
        if axis_from_vector is None:
            axis_from_vector = 'x'
        self.setCurrentText(axis_from_vector.upper())


class OptionalAxisComboBox(AbstractAxisComboBox):
    def __init__(self, *args, **kwargs):
        super(OptionalAxisComboBox, self).__init__(*args, **kwargs)
        self.axes = ['none'] + list(ALL_AXES)
        self.axes_vec = [()] + list(ALL_AXES_VEC)
        self.colors = list(((0, 0, 0),) + RGB_COLORS + RGB_COLORS)

        LOGGER.debug('self.axes: {}'.format(self.axes))
        LOGGER.debug('self.axes_vec: {}'.format(self.axes_vec))
        LOGGER.debug('self.colors: {}'.format(self.colors))

        self.set_items()


class MirrorPlaneComboBox(AbstractAxisComboBox):
    def __init__(self, *args, **kwargs):
        super(MirrorPlaneComboBox, self).__init__(*args, **kwargs)
        self.axes = ['none'] + list(MIRROR_PLANES)
        self.axes_vec = [None] + list(AXES_VEC)
        self.colors = list(((0, 0, 0),) + RGB_COLORS)

        LOGGER.debug('#' * 80)
        LOGGER.debug('self.axes: {}'.format(self.axes))
        LOGGER.debug('self.axes_vec: {}'.format(self.axes_vec))
        LOGGER.debug('self.colors: {}'.format(self.colors))
        LOGGER.debug('#' * 80)
        self.set_items()

    mirror_plane_index = ctrl_property('mirror_plane_index')
    mirror_plane = ctrl_property('mirror_plane')

    # def get(self):
    #     return self.get_axis_vec()

    def _set_mirror_plane_index(self, index):
        self.mirror_plane_index = index
        LOGGER.info('self.mirror_plane_index: {}'.format(
            self.mirror_plane_index))
        self.mirror_plane = self.get_axis_vec()

    def set_controller(self, controller):
        self._controller = controller
        self.currentIndexChanged.connect(self._set_mirror_plane_index)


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

    def set_items(self):
        self.items = list(self.types)
        for item in self.items:
            self.addItem(self.get_icon(item), item.capitalize())


class TransformTypeComboBox(TypeComboBox):
    """Transform Type"""
    def __init__(self, parent=None):
        super(TransformTypeComboBox, self).__init__(parent=parent)
        self.types = list(TRANSFORM_TYPES)
        self.types.insert(0, 'none')
        self.set_items()


class ShapeTypeComboBox(TypeComboBox):
    """Shape Type"""
    def __init__(self, parent=None):
        super(ShapeTypeComboBox, self).__init__(parent=parent)
        self.types = list(SHAPE_TYPES)
        self.types.insert(0, 'none')
        self.set_items()


class ShapePresetComboBox(TypeComboBox):
    """Shape Preset"""
    @staticmethod
    def get_icon(_type):
        return sw.SmartIcon(_type)

    def __init__(self, parent=None):
        super(ShapePresetComboBox, self).__init__(parent=parent)
        self.types = shapes_get_ordered_shapes_list(
            DEFAULT_CONTROLLER)
        self.set_items()

    def get(self):
        LOGGER.debug(self.types)
        value = self.currentText()
        LOGGER.debug(value)
        return value


class RigModeComboBox(TypeComboBox):
    """Rig Mode"""
    def __init__(self, parent=None):
        super(RigModeComboBox, self).__init__(parent=parent)
        self.types = list(RIG_MODES)
        self.types.insert(0, 'none')
        self.set_items()


class NamingConventionComboBox(TypeComboBox):
    """Naming Convention"""
    def __init__(self, *args, **kwargs):
        super(NamingConventionComboBox, self).__init__(*args, **kwargs)
        self.types = naming_conventions.get_convention_names()
        self.conventions = naming_conventions.get_conventions()
        self.set_items()
        self.setCurrentIndex(0)

    @staticmethod
    def get_icon(_type):
        kwargs = {'color': 'yellow'} if _type == 'supamonks' else {}
        return sw.SmartIcon(_type, **kwargs)

    def get(self):
        index = self.currentIndex()
        return_value = self.conventions[index]

        LOGGER.debug('checking returned naming convention...')
        check = naming_conventions.check_convention(return_value)
        LOGGER.debug('check: {}'.format(check))

        return return_value


class SidesComboBox(AbstractComboBox):
    @staticmethod
    def get_icon(side):
        return sw.SmartIcon(side)

    def __init__(self, *args, **kwargs):
        super(SidesComboBox, self).__init__(*args, **kwargs)
        self.sides = naming_conventions.get_sides()
        LOGGER.debug('self.sides: {}'.format(self.sides))
        self.set_items()

    def set_items(self):
        # sides = filter(None, self.sides.keys())
        # sides.insert(0, 'None')
        # LOGGER.info('sides: {}'.format(sides))
        for side in self.sides:
            LOGGER.debug('Adding item: {}'.format(side))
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
        self.types = list(DISPLAY_TYPES)
        self.set_items()

    def get(self):
        LOGGER.debug(self.types)
        # return self.types.get(self.currentText())
        # value = self.currentText()
        value = self.currentIndex()
        LOGGER.debug(value)
        return value
