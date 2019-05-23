from qtpy import QtWidgets, QtGui
from supa.tools.lib.py_tools.maya import shapes
from supa.tools.lib.py_tools.rigging import create, shapes_lib_manager
from supa.tools.lib.py_tools.ui.tools import ui_tools

reload(create)
reload(shapes_lib_manager)
reload(shapes)
reload(ui_tools)


class TypeComboBox(QtWidgets.QComboBox):
    @staticmethod
    def get_icon(_type):
        pixmap = QtGui.QPixmap(ui_tools.get_maya_icon(_type))
        return QtGui.QIcon(pixmap)

    def __init__(self, parent=None):
        super(TypeComboBox, self).__init__()
        self.types = []

    def fill(self, types):
        self.types = list(types)
        for _type in self.types:
            self.addItem(self.get_icon(_type), _type)

    def get(self):
        return self.types[self.currentIndex()]


class TransformTypeComboBox(TypeComboBox):
    '''
        Transform Type
    '''
    def __init__(self, parent=None):
        super(TransformTypeComboBox, self).__init__()
        types = list(create.TRANSFORM_TYPES)
        types.insert(0, 'none')
        self.fill(types)


class ShapeTypeComboBox(TypeComboBox):
    '''
        Shape Type
    '''
    def __init__(self, parent=None):
        super(ShapeTypeComboBox, self).__init__()
        types = list(shapes.SHAPE_TYPES)
        types.insert(0, 'none')
        self.fill(types)


class ShapePresetComboBox(TypeComboBox):
    '''
        Shape Preset
    '''
    @staticmethod
    def get_icon(_type):
        pixmap = QtGui.QPixmap(ui_tools.get_shape_icon(_type))
        return QtGui.QIcon(pixmap)

    def __init__(self, parent=None):
        super(ShapePresetComboBox, self).__init__()
        types = shapes_lib_manager.get_shapes_lib()
        self.fill(types)

    def get(self):
        return self.types.get(self.getCurrentText())
