__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core, ReM_lib
import shiboken2
import maya.cmds as mc
from PySide2.QtCore import Qt, QCoreApplication
from PySide2.QtWidgets import QDockWidget, QMainWindow
from maya.OpenMayaUI import MQtUtil


class DockWidget(QDockWidget):

    def __init__(self, parent=None, **kwargs):
        # init QDockWidget
        self.parent = parent or shiboken2.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)
        QDockWidget.__init__(self, self.parent)
        # get params
        self.name = ReM_core.getKwargs(kwargs, 'name', 'n', 'QDockWidget')
        self.widgets = ReM_core.getKwargs(kwargs, 'widgets', 'w', [])
        self.allowedAreas = ReM_core.getKwargs(kwargs, 'allowedAreas', 'aa', Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
        self.dockingArea = {'left': Qt.LeftDockWidgetArea, 'right': Qt.RightDockWidgetArea}
        self.floating = self.getFloatingState()
        self.docking = self.getDockingState()
        self.pos = self.getPosition()
        self.size = self.getSize()
        # set params
        self.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
        self.setWindowTitle(self.name)
        # set floating
        if self.floating:
            self.setFloating(self.floating)
            self.setWindowFlags(Qt.Window)
            self.move(self.pos[0], self.pos[1])
            self.resize(self.size[0]-16, self.size[1]-38)
        else:
            self.dockWidget(self.dockingArea[self.docking])
        # load widgets
        for widget in self.widgets:
            self.addWidget(widget)
        # actions
        self.dockLocationChanged.connect(self.dockingStateChanged)
        self.topLevelChanged.connect(self.onFloatingChanged)

    def closeEvent(self, event):
        """ close event """
        ReM_lib.saveOptionToPrefs(self.name + '_posX', self.frameGeometry().x())
        ReM_lib.saveOptionToPrefs(self.name + '_posY', self.frameGeometry().y())

    def resizeEvent(self, event):
        """ resize event """
        ReM_lib.saveOptionToPrefs(self.name + '_width', self.frameSize().width())
        ReM_lib.saveOptionToPrefs(self.name + '_height', self.frameSize().height())

    def keyPressEvent(self, *args, **kwargs):
        """ Because of fucking maya switch focus... """
        pass

    def resizeWidget(self):
        if self.floating:
            QCoreApplication.processEvents()
            self.resize(self.frameSize().width(), self.sizeHint().height())

    def dockWidget(self, dockingLocation):
        for dock in self.parent.findChildren(QDockWidget):
            if not dock.isFloating():
                if self.parent.dockWidgetArea(dock) == dockingLocation:
                    self.parent.tabifyDockWidget(dock, self)
                    break
        else:
            self.parent.addDockWidget(dockingLocation, self)

    def getPosition(self):
        """
        get qdockwidget position
        :return: position
        """
        ReM_lib.saveOptionToPrefs(self.name + '_posX', self.frameGeometry().x(), o=False)
        ReM_lib.saveOptionToPrefs(self.name + '_posY', self.frameGeometry().y(), o=False)
        self.pos = (mc.optionVar(q=self.name + '_posX'), mc.optionVar(q=self.name + '_posY'))
        return self.pos

    def getSize(self):
        """
        get qdockwidget size
        :return: size
        """
        ReM_lib.saveOptionToPrefs(self.name + '_width', self.frameSize().width(), o=False)
        ReM_lib.saveOptionToPrefs(self.name + '_height', self.frameSize().height(), o=False)
        self.size = (mc.optionVar(q=self.name + '_width'), mc.optionVar(q=self.name + '_height'))
        return self.size

    def getFloatingState(self):
        """ get floating state """
        ReM_lib.saveOptionToPrefs(self.name + '_floatState', 0, o=False)
        self.floating = mc.optionVar(q=self.name + '_floatState')
        return self.floating

    def getDockingState(self):
        """ get docking state """
        ReM_lib.saveOptionToPrefs(self.name + '_dockState', 'left', o=False)
        self.docking = mc.optionVar(q=self.name + '_dockState')
        return self.docking

    def addWidget(self, widget):
        w = widget
        w.parent = self
        self.setWidget(w)
        if not widget in self.widgets:
            self.widgets.append(widget)

    def dockingStateChanged(self, area):
        """ Callback that will save the docking area of the widget in an optionVar """
        location = 'left'
        if area == Qt.LeftDockWidgetArea:
            location = 'left'
        elif area == Qt.RightDockWidgetArea:
            location = 'right'
        ReM_lib.saveOptionToPrefs(self.name + '_dockState', location)
        self.docking = area

    def onFloatingChanged(self, floating):
        ReM_lib.saveOptionToPrefs(self.name + '_floatState', floating)
        if floating:
            self.setWindowFlags(Qt.Window)
            self.setVisible(True)
        else:
            self.setWindowFlags(Qt.Widget)
            self.setVisible(True)
        self.floating = floating
        self.size = self.geometry()
        self.resizeWidget()