import logging
from qtpy import QtWidgets, QtGui
from supa.tools.lib.py_tools.maya import lib
from supa.tools.lib.py_tools.rigging import shapes_lib_manager
from supa.tools.lib.ressources import ressources_manager

reload(lib)
reload(shapes_lib_manager)
reload(ressources_manager)

SPACE = ' ' * 4


class TypeComboBox(QtWidgets.QComboBox):
    @staticmethod
    def get_icon(_type):
        logger = logging.getLogger('get_icon')
        logger.setLevel(logging.INFO)
        logger.debug('_type: {}'.format(_type))
        icon_path = ressources_manager.get_icon_path(_type)
        logger.debug('{}icon_path: {}'.format(SPACE, icon_path))
        pixmap = QtGui.QPixmap(icon_path)
        return QtGui.QIcon(pixmap)

    def __init__(self, parent=None):
        super(TypeComboBox, self).__init__()
        self.types = []

    def fill(self):
        for _type in self.types:
            self.addItem(self.get_icon(_type), _type)

    def get(self):
        value = self.types[self.currentIndex()]
        if value == 'none':
            return None
        else:
            return value


class TransformTypeComboBox(TypeComboBox):
    '''
        Transform Type
    '''
    def __init__(self, parent=None):
        super(TransformTypeComboBox, self).__init__()
        self.types = list(lib.TRANSFORM_TYPES)
        self.types.insert(0, 'none')
        self.fill()


class ShapeTypeComboBox(TypeComboBox):
    '''
        Shape Type
    '''
    def __init__(self, parent=None):
        super(ShapeTypeComboBox, self).__init__()
        self.types = list(lib.SHAPE_TYPES)
        self.types.insert(0, 'none')
        self.fill()


class ShapePresetComboBox(TypeComboBox):
    '''
        Shape Preset
    '''
    @staticmethod
    def get_icon(_type):
        icon_path = ressources_manager.get_icon_path(_type)
        print '{0}\nicon_path: {1}\n{0}'.format('-' * 80, icon_path)
        pixmap = QtGui.QPixmap(icon_path)
        return QtGui.QIcon(pixmap)

    def __init__(self, parent=None):
        super(ShapePresetComboBox, self).__init__()
        self.types = shapes_lib_manager.get_shapes_lib()
        self.fill()

    def get(self):
        print self.types
        # return self.types.get(self.currentText())
        return self.currentText()
