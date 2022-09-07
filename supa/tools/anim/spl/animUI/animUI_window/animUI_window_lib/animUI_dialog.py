try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance

from qtpy import QtGui, QtCore, QtWidgets
try:
    from maya import OpenMayaUI as mui
    from maya.app.general.mayaMixin import MayaQWidgetDockableMixin
except ImportError:
    raise RuntimeError("Cannot import %r without Maya" % __file__)

from .animUI_mainWidget import animUI_mainWidget


class animUI_dialog(MayaQWidgetDockableMixin, QtWidgets.QDialog):
    def __init__(self, toolname, parent = None):
        self.toolname = toolname

        # self.clean_before_openning()

        self.ANIMUI_SHOW_VIEW = 0
        self.ANIMUI_COUNT     = 0

        super(animUI_dialog, self).__init__(parent= parent)
        self.setObjectName(self.toolname)
        self.setWindowTitle('Anim UI  -  Pyside')
        self.setWindowFlags(QtCore.Qt.Tool)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)

        color = QtGui.QColor(20, 90, 110)
        self.setStyleSheet("QWidget { background-color: %s }" % color.name())
        self.width  = 500
        self.height = 600
        self.setMinimumWidth(self.width)
        self.resize(self.width, self.height)

        self.layout_main = QtWidgets.QVBoxLayout()
        self.layout_main.setContentsMargins(0, 0, 0, 0)
        self.setLayout(self.layout_main)

    def replace_by_view(self):
        self.wid_main = animUI_mainWidget.animUI_mainWidget(self, '')
        self.layout_main.addWidget(self.wid_main)

    def closeEvent(self, event):
        print('\n#####     Closing ANIM UI     #####\n')

    def floatingChanged(self, isFloating):
        if self.isFloating():
            self.resize(400, 600)
        else:
            self.setMinimumSize(400,600)

    def keyPressEvent(self, *args, **kwargs):
        '''
        override maya focus
        '''
        pass

    def showEvent(self, event):
        self.ANIMUI_COUNT += 1
        # si self.ANIMUI_COUNT est impair et que self.ANIMUI_COUNT n'est pas egal a 1
        if not (self.ANIMUI_COUNT % 2) == 0  and  not self.ANIMUI_COUNT ==1  and   self.ANIMUI_SHOW_VIEW == 0:
            self.replace_by_view()
            self.ANIMUI_SHOW_VIEW = 1

    def hideEvent(self, event):
        self.ANIMUI_COUNT += 1

    def clean_before_openning(self):
        mayaMainWindowPtr = mui.MQtUtil.mainWindow()
        mayaMainWindow    = wrapInstance(int(mayaMainWindowPtr), QtWidgets.QMainWindow)  # Important that it's QMainWindow, and not QWidget/QDialog

        # Go through main window's children to find any previous instances
        for obj in mayaMainWindow.children():
            try:
                if obj.widget().objectName() == self.toolname:
                    # If they share the same name then remove it
                    print(('# Deleting instance {0}'.format(obj)))
                    mayaMainWindow.removeDockWidget(obj)
                    # Delete it for good
                    obj.setParent(None)
                    obj.close()
            except:
                pass