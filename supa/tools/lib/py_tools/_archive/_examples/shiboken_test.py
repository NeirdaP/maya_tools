"""This Is A Template Of qtpy Programs In Maya"""

from qtpy.QtCore import *
from qtpy.QtGui import *

from maya import OpenMayaUI
from maya import cmds

import shiboken

class Window(QDialog):
    """docstring for Window"""

    def __init__(self, *args, **kwargs):
        super(Window, self).__init__(*args, **kwargs)

        # custom code here
        self.resize(500, 500)

def getMainWindow():
    ptr = OpenMayaUI.MQtUtil.mainWindow()
    mainWin = shiboken.wrapInstance(long(ptr), QMainWindow)
    return mainWin

def show():
    win = Window(parent = getMainWindow())
    win.show()
    win.raise_()

show()