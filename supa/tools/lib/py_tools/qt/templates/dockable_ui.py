try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance
from qtpy import QtCore, QtWidgets
import maya
import logging
# from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

LOGGER = logging.getLogger('|')
LOGGER.setLevel(logging.INFO)

SPACE = ' ' * 4


# class DockableUi(MayaQWidgetDockableMixin, QtWidgets.QDialog):
class DockableUi(QtWidgets.QDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'dockable_ui'

    def __init__(self, parent=None):

        logger = logging.getLogger('__init__')
        logger.setLevel(logging.INFO)

        # Delete any previous instances that is detected.
        # (Do this before parenting self to main window!)
        self.delete_instances()

        maya_window = self._get_maya_window()

        super(DockableUi, self).__init__(parent=maya_window)

        # Setup window's properties
        logger.debug('Setting Window Flags...')
        # self.setWindowFlags(
        #     self.windowFlags() |
        #     QtCore.Qt.WindowStaysOnTopHint |
        #     QtCore.Qt.Window
        # )
        self.setObjectName(self.__class__.ui_name)
        self.setWindowTitle(self.__class__.ui_name)
        self.resize(10, 10)

        logger.debug('self.parent().children():')
        for _ in self.parent().children():
            logger.debug('{}- {}'.format(SPACE, _.__class__))

    # Private methods #########################################################
    def _get_maya_window(self):
        maya_main_window_ptr = maya.OpenMayaUI.MQtUtil.mainWindow()

        # Important that it's QMainWindow, and not QWidget/QDialog
        return wrapInstance(
            long(maya_main_window_ptr), QtWidgets.QMainWindow)

    # If it's floating or docked, this will run and delete it self when it
    # closes.
    # You can choose not to delete it here so that you can still re-open it
    # through the right-click menu, but do disable any callbacks/timers that
    # will eat memory.
    def closeEvent(self, event):
        self.delete_instances()

    # Delete any instances of this class
    def delete_instances(self):
        logger = logging.getLogger('delete_instances')
        logger.setLevel(logging.INFO)

        # Go through main window's children to find any previous instances
        maya_main_window = self._get_maya_window()
        for obj in maya_main_window.children():
            logger.debug("{}- obj: '{}'".format(SPACE, obj))

            if obj.objectName() == self.__class__.ui_name:
                # Compare object names
                logger.debug(
                    "{}Comparing names: {} with {}".format(
                        SPACE * 2, obj.objectName(),
                        self.__class__.ui_name))

                # If they share the same name then remove it
                # Delete it for good
                logger.debug(
                    "{}Deleting instance '{}'".format(SPACE * 5, obj))
                obj.close()
                obj.setParent(None)
                obj.deleteLater()
