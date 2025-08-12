import traceback
import maya
import maya.OpenMayaUI as mui
from shiboken import wrapInstance
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin
from qtpy import QtCore, QtGui
from maya_tools.src.lib.py_tools.spl import spl_mainWidget
from maya_tools.src.lib.py_tools.spl import spl_windowUtilities
import supa.lib.py_tools.debug_lib as dg

# reload(spl_mainWidget)
# reload(spl_windowUtilities)
# reload(dg)

# from spl_window.spl_window_lib.spl_mainDialog_lib.spl_mainWidget \
# import spl_mainWidget as mw

# from spl_window.spl_utilities_lib.spl_windowUtilities \
# import spl_windowUt   as wut


maya_main_window = wrapInstance(int(mui.MQtUtil.mainWindow()), QtWidgets.QWidget)


class SplMainDialog(MayaQWidgetDockableMixin, QtWidgets.QDialog):
    toolName = 'spl_dialog'

    def __init__(self, parent=None):
        super(SplMainDialog, self).__init__(parent)

        # Attributes
        self.debug = 1
        self.wut = spl_windowUtilities.SplWindowUt()

        LOGGER.info(2, self.debug, "SplMainDialog({})...".format(parent))

        # Main Dialog Settings
        self.setObjectName(self.__class__.toolName)
        width = 100
        height = 100
        self.setWindowTitle("Supa Pose Library - 3.0")
        self.setWindowFlags(QtCore.Qt.Tool)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.resize(width, height)
        self.sizeHint()
        self.close_on_openning()

        # Main Layout
        self.main_layout = self.wut.create_QVBLayoutTop(self, width, 0)
        self.main_widget = spl_mainWidget.SplMainWidget(self)
        self.main_layout.addWidget(self.main_widget)

    def get_selected_user(self):
        return self.main_widget.get_selected_user()

    def get_selected_project(self):
        return self.main_widget.get_selected_project()

    def get_selected_asset(self):
        return self.main_widget.get_selected_asset()

    def close_on_openning(self):
        for child in maya_main_window.children():
            if type(child) == maya.app.general.mayaMixin.MayaQDockWidget:
                try:
                    if child.widget().objectName() == self.__class__.toolName:
                        child.setParent(None)
                        child.deleteLater()
                except Exception:
                    traceback.print_exc()
