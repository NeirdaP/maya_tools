### ---------------------------- ###
###        Rig-Test Dialog       ###
### ---------------------------- ###
### Add Warning and Comment      ###
### after character rigTest      ###
### ____________________________ ###
### This file is to call in Maya ###
### ---------------------------- ###

import inspect
import sys
import os

import maya
import maya.OpenMayaUI as mui
try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance

from qtpy import QtGui, QtCore, QtWidgets
maya_main_window = wrapInstance(int(mui.MQtUtil.mainWindow()), QtWidgets.QWidget)

def rigTest_dial_run():
    # ---------------------------------------------------------
    ## CLEAN modules
    init_modules = list(sys.modules.keys())
    for m in init_modules:
        if 'rigTest' in m:
            del (sys.modules[m])
            print('Delete module ', m)
    # ---------------------------------------------------------
    print('Openning RigTest_dial for warning and comment')
    ## Source filepath
    filename   = inspect.getsourcefile(lambda: 0)
    filepath   = os.path.dirname(os.path.abspath(filename))
    folderpath = filepath.replace('\\rigTests', '')
    print('\npath : ', folderpath)
    sys.path.append(os.path.dirname(os.path.abspath(folderpath)))

    closeOnOpenning('rigTest_dial')

    from . import rigTest_widget
    dial   = QtWidgets.QDialog(maya_main_window)
    dial.setAttribute(QtCore.Qt.WA_DeleteOnClose)
    dial.setObjectName('rigTest_dial')
    dial.resize(450,400)
    dial.setWindowTitle('RigTest - Warning and Commentary')
    layout = QtWidgets.QVBoxLayout()
    layout.setContentsMargins(0,0,0,0)
    dial.setLayout(layout)

    wid    = rigTest_widget.rigTest_widget()
    layout.addWidget(wid)

    dial.show()


def closeOnOpenning(toolName):
    for child in maya_main_window.children():
        try:
            if child.objectName() == toolName:
                child.setParent(None)
                child.deleteLater()
        except:
            pass