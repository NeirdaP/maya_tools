from .spl_mainWidget import spl_mainWidget as mw
from spl.spl_window.spl_utilities_lib import spl_windowUt as wut


import maya
import maya.OpenMayaUI as mui
try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance

from qtpy import QtGui, QtCore, QtWidgets
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin


class spl_mainDialog(MayaQWidgetDockableMixin, QtWidgets.QDialog):
    toolName = 'spl_dialog'

    def __init__(self, parent=None):
        self.closeOnOpenning()
        super(spl_mainDialog, self).__init__(parent)
        self.setObjectName(self.__class__.toolName)
        w = 400
        h = 500
        self.setWindowTitle("Supa Pose Library - 2.0")
        self.setWindowFlags(QtCore.Qt.Tool)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.resize(w,h)

        self.layout_main = wut().create_QVBLayoutTop(self, w, 0)

        self.wid_main    = mw(self)

        self.layout_main.addWidget(self.wid_main)


    def closeOnOpenning(self):
        maya_main_window = wrapInstance(long(mui.MQtUtil.mainWindow()), QtWidgets.QWidget)
        for child in maya_main_window.children():
            if type(child) == maya.app.general.mayaMixin.MayaQDockWidget:
                try:
                    if child.widget().objectName() == self.__class__.toolName:
                        child.setParent(None)
                        child.deleteLater()
                except:
                    pass