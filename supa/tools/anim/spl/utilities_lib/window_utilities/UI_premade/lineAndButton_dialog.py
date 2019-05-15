import sys, os
try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance

from qtpy import QtGui, QtCore, QtWidgets
from maya import OpenMayaUI as mui

def import_commands():
    this_path = os.path.dirname(__file__)
    path   = this_path.replace('\\UI_premade', '') or this_path.replace('/UI_premade', '')
    path_toBeSure = path.replace('\\UI_premade', '')
    if not path_toBeSure in sys.path:
        sys.path.append(path_toBeSure)
import_commands()

import layout
import button


class lineAndButton_dialog(QtWidgets.QDialog):
    def __init__(self, title='Title', toolName='lineAndButton_dialog', parent=None, command=''):
        self.parent   = parent
        self.title    = title
        self.toolName = toolName
        self.command = command
        self.maya_win = wrapInstance(long(mui.MQtUtil.mainWindow()), QtWidgets.QMainWindow)

        self.clean_before_openning()

        if not self.parent:
            self.parent = self.maya_win
        # ----------------------------------------------------------------------
        super(lineAndButton_dialog, self).__init__(self.parent)
        self.setObjectName(self.toolName)
        self.setWindowTitle(self.title)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.setWindowFlags(QtCore.Qt.Tool)
        self.resize(300, 100)
        # ----------------------------------------------------------------------

        self.layout_main = layout.layout().create_qhboxlayout(spacing=10, marges=(10, 10, 10, 10), parent=self)

        # ----------------------------------------------------------------------
        self.line = QtWidgets.QLineEdit()
        self.btn  = button.button().create_button('Do Something')

        self.layout_main.addWidget(self.line)
        self.layout_main.addWidget(self.btn)

        if self.command:
            self.btn.clicked.connect(self.command)
        else:
            self.btn.clicked.connect(self.do_something)

    def do_something(self):
        text = self.line.text()
        print 'Text written : %s' % (text,)



    def clean_before_openning(self):
        for obj in self.maya_win.children():
            try:
                if obj.objectName() == self.toolName:
                    print ('Deleting instance {0}'.format(obj))
                    obj.setParent(None)
                    obj.close()
            except:
                pass