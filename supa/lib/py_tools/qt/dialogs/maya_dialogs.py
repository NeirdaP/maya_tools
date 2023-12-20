import pymel.core as pm
from maya.OpenMayaUI import MQtUtil
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

from supa.lib.py_tools.qt.smart_widgets import SmartIcon

try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance

from qtpy.QtWidgets import QDialog, QMainWindow


class MayaQDialog(QDialog):
    @staticmethod
    def get_maya_window():
        if not MQtUtil:
            return None
        maya_main_window_ptr = MQtUtil.mainWindow()
        # Important that it's QMainWindow, and not QWidget/QDialog
        return wrapInstance(int(maya_main_window_ptr), QMainWindow)

    def __init__(self, parent=None):
        super().__init__(parent=parent if parent else self.get_maya_window())


    @property
    def maya_window(self):
        return self.get_maya_window()


class MayaDockableDialog(MayaQWidgetDockableMixin, QDialog):
    """Dockable Ui Class."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'maya_dockable_dialog'
    icon_name = None

    def __init__(self):
        super().__init__()
        self.setWindowTitle(self.__class__.ui_name)
        if self.icon_name:
            self.setWindowIcon(SmartIcon(self.icon_name))
        self.resize(10, 10)

class MayaDockableDialogOld(MayaQWidgetDockableMixin, MayaQDialog):
    """
    Dockable Ui Class.
    DEPRECATED - Makes Maya unstable when docking and then undocking the Dialog.
    """

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'maya_dockable_dialog'
    icon_name = None
    keep_unique = True

    def __init__(self, *args, **kwargs):
        """
        Constructor.

        Delete any previous instances that is detected.
        (Do this before parenting self to main window!)
        """

        if self.keep_unique:
            self.delete_instances()

        super().__init__(*args, **kwargs)

        # Setup window's properties
        if self.keep_unique:
            ui_name = self.__class__.ui_name
        else:
            ui_name = self.get_unique_name(self.__class__.ui_name)
        self.setObjectName(ui_name)
        self.setWindowTitle(self.objectName())

        if self.icon_name:
            self.setWindowIcon(SmartIcon(self.icon_name))
        self.resize(10, 10)

        # # dockable function
        # self.dock_control = None
        # if dockable:
        #     self.dock_control = pm.dockControl(area='left',
        #                                        content=class_ui_name,
        #                                        retain=False,
        #                                        allowedArea=['all', ])

    @property
    def maya_window_children_names(self):
        names = [obj.objectName() for obj in (self.maya_window.children())]
        return names

    @property
    def workspace_name(self):
        return f'{self.objectName()}WorkspaceControl'

    @property
    def controls(self):
        return [ui for ui in pm.lsUI(controls=True)
                if isinstance(ui, pm.uitypes.PyUI)]

    def delete_instances(self):
        """Delete any instances of this class."""
        # Go through main window's children to find any previous instances
        if self.maya_window:
            for obj in self.maya_window.children():
                if obj.objectName() == self.__class__.ui_name:
                    # Compare object names
                    # If they share the same name then remove it
                    # Delete it for good
                    obj.close()
                    obj.setParent(None)
                    obj.deleteLater()

    def get_unique_name(self, base_name):
        existing_short_names = [_.name().split('|')[-1] for _ in
                                self.controls
                                if base_name in _.name()]
        new_name = base_name
        suffix = 1
        while new_name in existing_short_names:
            new_name = f"{base_name}{suffix}"
            suffix += 1
        return new_name

    def closeEvent(self, event):
        """
        Sub-Classed closeEvent.

        If it's floating or docked, this will run and delete it self when it
        closes.
        You can choose not to delete it here so that you can still re-open it
        through the right-click menu, but do disable any callbacks/timers that
        will eat memory.
        """
        if self.keep_unique:
            self.delete_instances()
        else:
            pass
