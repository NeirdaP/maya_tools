from qtpy import QtWidgets
try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance
from maya.OpenMayaUI import MQtUtil


class _MayaQDialog(QtWidgets.QDialog):
    def __init__(self, *args, **kwargs):
        super(_MayaQDialog, self).__init__(
            parent=kwargs.get('parent', self.maya_window))
        self._maya_window = None

    @property
    def maya_window(self):
        if MQtUtil:
            maya_main_window_ptr = MQtUtil.mainWindow()

            self._maya_window = wrapInstance(
                int(maya_main_window_ptr), QtWidgets.QMainWindow)
        # Important that it's QMainWindow, and not QWidget/QDialog
        # print 'maya_window: {}'.format(self._maya_window)
        return self._maya_window


class MayaDockableDialog(_MayaQDialog):
    """Dockable Ui Class."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'smart_dialogs'

    def __init__(self, *args, **kwargs):
        """
        Constructor.

        Delete any previous instances that is detected.
        (Do this before parenting self to main window!)
        """

        self.delete_instances()
        # super(MayaDockableDialog, self).__init__(parent=parent)
        super(MayaDockableDialog, self).__init__(*args, **kwargs)

        # Setup window's properties
        self.setObjectName(self.__class__.ui_name)
        title = self.__class__.ui_name
        # title = '{} ({})'.format(self.__class__.ui_name, self.parent())
        self.setWindowTitle(title)
        self.resize(10, 10)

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
        if self.maya_window:
            # print 'self.maya_window: {}'.format(self.maya_window)
            for obj in self.maya_window.children():
                if obj.objectName() == self.__class__.ui_name:
                    # Compare object names
                    # If they share the same name then remove it
                    # Delete it for good
                    obj.close()
                    obj.setParent(None)
                    obj.deleteLater()
