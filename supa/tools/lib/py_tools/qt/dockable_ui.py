"""Dockabl Ui Module."""
try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance
from qtpy import QtCore, QtWidgets
import maya
import logging
# from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

print 'dockable_ui module imported.'


SPACE = ' ' * 4


# class DockableUi(MayaQWidgetDockableMixin, QtWidgets.QDialog):
class DockableUi(QtWidgets.QDialog):
    """Dockable Ui Class."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'dockable_ui'

    def __init__(self, parent=None):
        """
        Constructor.

        Delete any previous instances that is detected.
        (Do this before parenting self to main window!)
        """
        self.delete_instances()

        maya_window = self._get_maya_window()

        super(DockableUi, self).__init__(parent=maya_window)

        # Setup window's properties
        logging.debug('Setting Window Flags...')
        self.setObjectName(self.__class__.ui_name)
        self.setWindowTitle(self.__class__.ui_name)
        self.resize(10, 10)

        logging.debug('self.parent().children():')
        for _ in self.parent().children():
            logging.debug('{}- {}'.format(SPACE, _.__class__))

    def _get_maya_window(self):
        maya_main_window_ptr = maya.OpenMayaUI.MQtUtil.mainWindow()

        # Important that it's QMainWindow, and not QWidget/QDialog
        return wrapInstance(
            long(maya_main_window_ptr), QtWidgets.QMainWindow)

    def closeEvent(self, event):
        """
        Sub-Classed closeEvent.

        If it's floating or docked, this will run and delete it self when it
        closes.
        You can choose not to delete it here so that you can still re-open it
        through the right-click menu, but do disable any callbacks/timers that
        will eat memory.
        """
        self.delete_instances()

    def delete_instances(self):
        """Delete any instances of this class."""
        # Go through main window's children to find any previous instances
        maya_main_window = self._get_maya_window()
        for obj in maya_main_window.children():
            logging.debug("{}- obj: '{}'".format(SPACE, obj))

            if obj.objectName() == self.__class__.ui_name:
                # Compare object names
                logging.debug(
                    "{}Comparing names: {} with {}".format(
                        SPACE * 2, obj.objectName(),
                        self.__class__.ui_name))

                # If they share the same name then remove it
                # Delete it for good
                logging.debug(
                    "{}Deleting instance '{}'".format(SPACE * 5, obj))
                obj.close()
                obj.setParent(None)
                obj.deleteLater()
