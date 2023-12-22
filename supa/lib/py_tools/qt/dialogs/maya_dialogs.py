from maya.OpenMayaUI import MQtUtil
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

from supa.lib.py_tools.qt.smart_widgets import SmartIcon

try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance

from qtpy.QtWidgets import QDialog, QMainWindow


class MayaDialog(MayaQWidgetDockableMixin, QDialog):
    """
    Dockable UI class designed for Autodesk Maya.

    This class inherits from MayaQWidgetDockableMixin and QDialog, providing a
    base for creating dockable dialogs within the Maya environment.

    Attributes:
        ui_name (str): The unique name used to identify and distinguish the
        dialog.
        icon_name (str): The name of the icon for the dialog. If provided,
            it is set as the window icon using SmartIcon.

    Methods:
        get_maya_window(): Static method that returns the main Maya window.
        __init__(parent=None): Constructor method, deletes any previous
            instances of the dialog before creating a new one.
        maya_window: Property method that returns the main Maya window.
        delete_instances(maya_window=None): Deletes any existing instances
            of this class within the specified Maya window.
    """

    # ui_name should be unique to clear previous instance
    ui_name = 'maya_dialog'
    icon_name = None

    # @staticmethod
    # def get_maya_window():
    #     if not MQtUtil:
    #         return None
    #     maya_main_window_ptr = MQtUtil.mainWindow()
    #     # Important that it's QMainWindow, and not QWidget/QDialog
    #     return wrapInstance(int(maya_main_window_ptr), QMainWindow)

    def __init__(self, parent=None):
        """
        Constructor.

        Delete any previous instances that is detected.
        (Do this before parenting self to main window!)
        """
        # maya_window = self.get_maya_window()
        # self.delete_instances(maya_window)

        super().__init__()
        # super().__init__(parent=parent if parent else maya_window)

        # Setup window's properties
        self.setWindowTitle(self.ui_name)
        if self.icon_name:
            self.setWindowIcon(SmartIcon(self.icon_name))
        self.resize(10, 10)

    # def delete_instances(self, maya_window=None):
    #     """Delete any instances of this class."""
    #     # Go through main window's children to find any previous instances
    #     if not maya_window:
    #         maya_window = self.get_maya_window()
    #     if not maya_window:
    #         return
    #
    #     for obj in maya_window.children():
    #         if obj.objectName() == self.ui_name:
    #             obj.close()
    #             obj.setParent(None)
    #             obj.deleteLater()

    # def closeEvent(self, event):
    #     """
    #     Sub-Classed closeEvent.
    #
    #     If it's floating or docked, this will run and delete itself when it
    #     closes.
    #     """
    #     self.delete_instances()
