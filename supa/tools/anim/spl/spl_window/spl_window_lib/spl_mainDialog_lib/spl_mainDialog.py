from .spl_mainWidget import spl_mainWidget as mw

try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance

from qtpy import QtGui, QtCore, QtWidgets
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

spl_dialog = None


def DockableSPLDialog():
    global spl_dialog

    from maya import OpenMayaUI as omui
    import maya.cmds as cmds

    if spl_dialog is None:
        # Create a custom mixin widget for the first time
        spl_dialog = SPLDialog()

    spl_dialog.show(dockable=True, area='left', floating=False, width=200)

    if int(cmds.about(version=True)) > 2015:
        workspace_control = spl_dialog.objectName() + "WorkspaceControl"
        cmds.workspaceControl(
            workspace_control, e=True,
            wp="free", width=200, hp="free", height=200,
        )

        workspaces = cmds.lsUI(type='workspaceControl')
        sibling_workspace = ''
        for workspace in workspaces:
            if 'main' in workspace.lower() or 'kabaret' in workspace.lower():
                sibling_workspace = workspace
                break
        if sibling_workspace:
            cmds.workspaceControl(workspace_control, e=True,
                                  dockToControl=[sibling_workspace, 'left'])
            cmds.workspaceControl(workspace_control, e=True,
                                  dockToPanel=[sibling_workspace, 'left', True])
    return spl_dialog


class SPLDialog(MayaQWidgetDockableMixin, QtWidgets.QDialog):
    toolName = 'spl_dialog'

    def __init__(self, parent=None):
        super(SPLDialog, self).__init__(parent)
        self.setObjectName(self.__class__.toolName)
        self.setWindowTitle("Supa Pose Library - 2.0")
        self.setWindowFlags(QtCore.Qt.Tool)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)

        self.layout_main = QtWidgets.QVBoxLayout(self)
        self.setLayout(self.layout_main)

        self.wid_main = mw(self)

        self.layout_main.addWidget(self.wid_main)
