import sys, os
try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance

from qtpy import QtGui, QtCore, QtWidgets
from maya import OpenMayaUI as mui

def import_commands():
    this_path = os.path.dirname(__file__)
    path   = this_path.replace('UI_premade', '')
    if not path in sys.path:
        sys.path.append(path)
import_commands()
import layout


class basic_forMayaDialog(QtWidgets.QDialog):
    def __init__(self, title='Title', toolName='basic_forMaya_dial', parent=None):
        self.parent   = parent
        self.title    = title
        self.toolName = toolName
        self.maya_win = wrapInstance(long(mui.MQtUtil.mainWindow()), QtWidgets.QMainWindow)

        if not self.parent:
            self.parent = self.maya_win

        super(basic_forMayaDialog, self).__init__(self.parent)
        self.setObjectName(self.toolName)
        self.setWindowTitle(self.title)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.setWindowFlags(QtCore.Qt.Tool)

        self.layout_main = layout.layout().create_qvboxlayout(spacing=10, marges=(0, 0, 0, 0), parent=self)

        # self.move_position()

    def move_position(self):
        '''
        Deplace le widget pas loin de son parent
        :return:
        '''
        ref   = self.parent.mapToGlobal(self.parent.pos())
        x = ref.x() + (ref.x()/2)
        y = ref.y() + (ref.y() / 2)
        self.move(x, y)

    def declare_toolName(self, name):
        self.toolName = name

    def _clean_before_openning(self):
        for obj in self.maya_win.children():
            try:
                if obj.objectName() == self.toolName:
                    print ('Deleting instance {0}'.format(obj))
                    obj.setParent(None)
                    obj.close()
            except:
                pass