# Standard Libraries
from __future__ import print_function
import logging
import sys
import importlib

from PySide2.QtCore import Qt, QSettings, QTimer
from PySide2.QtGui import QKeySequence
from PySide2.QtWidgets import QWidget, QVBoxLayout, QAction, QMessageBox
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin
from six import exec_

# Qt
from qtpy import QtCore

from maya_tools.src.services._utils import get_project_toolbox
from maya_tools.src.services.module_tools import remove_modules_from_packages
from maya_tools.src.services.view.message_box import MessageBox
from maya_tools.src.services.view.tools_tab import ToolsTab

# Maya

try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance


# Maya Tools - Services
from maya_tools.src.services.constants import existing_tools

supa_tools_module_names = existing_tools

tool_view = None

SPACE = ' ' * 4
TOOL_WIDTH = 300


def get_html_from_value(value):
    if not value:
        return ''
    if isinstance(value, list):
        html = ['<ul>']
        for item in value:
            html.append('<li>%s</li>' % get_html_from_value(item))
        html.append('</ul>')
        return ' '.join(html)
    return str(value)


def _defer_tabbing(workspace_control):
    from maya import cmds
    try:
        if cmds.workspaceControl(workspace_control, exists=True):
            # Find the Channel Box workspace control
            if cmds.workspaceControl("ChannelBoxLayerEditor", exists=True):
                # Tab SupaTools into the Channel Box tabs
                cmds.workspaceControl(workspace_control, e=True,
                        tabToControl=["ChannelBoxLayerEditor", -1])
                print(
                    "Tabbed %s into ChannelBoxLayerEditor" % workspace_control)
            else:
                # Fallback: dock to main window if channel box doesn't exist
                cmds.workspaceControl(workspace_control, e=True,
                        dockToMainWindow=("left", 1))
                print("Docked %s to main window left" % workspace_control)
    except Exception as e:
        print("Deferred tabbing failed:", e)

def _defer_tabbing_bis(workspace_control, showRepr):
    from maya import cmds
    # Make sure it exists
    if cmds.workspaceControl(workspace_control, exists=True):
        # Dock it explicitly to the Channel Box (or another control)
        if cmds.workspaceControl("ChannelBoxLayerEditor", exists=True):
            cmds.workspaceControl(workspace_control, e=True,
                                  dockToControl=["ChannelBoxLayerEditor",
                                                 "right"])
        else:
            # Fallback: dock to Maya's main window if Channel Box doesn't exist
            cmds.workspaceControl(workspace_control, e=True,
                                  dockToMainWindow=("right", 1))

    if int(cmds.about(version=True)) > 2015:
        workspace_control = tool_view.objectName() + "WorkspaceControl"
        cmds.workspaceControl(workspace_control, e=True, wp="free", width=200,
                hp="free", height=200, )

        workspaces = cmds.lsUI(type='workspaceControl')
        sibling_workspace = ''
        for workspace in workspaces:
            if "ChannelBoxLayerEditor" in workspace:
                sibling_workspace = workspace
                break
        if sibling_workspace:
            cmds.workspaceControl(workspace_control, e=True,
                    tabToControl=[sibling_workspace, -1])
    if showRepr and 'right' not in showRepr:
        exec_('tool_view.' + showRepr, globals(), locals())


def DockableWidgetUIScript(session, environment_oid, kabaret_context_oid):
    global tool_view

    from maya import cmds

    if tool_view is None:
        # Create a custom mixin widget for the first time
        tool_view = ToolsView(session, environment_oid, kabaret_context_oid)

        shelf = ''
        shelfs = cmds.lsUI(type='shelfLayout')
        if not shelfs:
            cmds.ToggleShelf()
        for shelf_layout in cmds.lsUI(type='shelfLayout'):
            if 'supatools' in shelf_layout.lower():
                shelf = shelf_layout
                break

        if shelf:
            cmds.deleteUI(shelf)

        for tab in cmds.lsUI(type='tabLayout'):
            if 'shelf' in tab.lower():
                shelf = cmds.shelfLayout("SupaToolsShelf", parent=tab)

        cmds.shelfButton(
            label="OpenSupaTools",
            annotation='Open Supa Tools',
            image1='commandButton.png',
            command=(
                'from maya_tools.supa_tools_install import tool_view; tool_view.show();'
            ),
            sourceType="python",
            parent=shelf)
        if not shelfs:
            cmds.ToggleShelf()
    settings = QtCore.QSettings()
    showRepr = settings.value("supa_tools/showRepr", '')

    # Nuke workspaceControl
    workspace_control = tool_view.objectName() + "WorkspaceControl"
    # if cmds.workspaceControl(workspace_control, exists=True):
    #     cmds.deleteUI(workspace_control)

    # show the widget (creates workspaceControl asynchronously)
    tool_view.show(dockable=True, area='right', floating=False,
            width=TOOL_WIDTH)

    # Defer docking commands so Maya has time to create the workspaceControl
    cmds.evalDeferred(lambda: _defer_tabbing(workspace_control),
                      lowestPriority=True)

    # cmds.evalDeferred(lambda: _defer_tabbing_bis(workspace_control, showRepr),
    #                   lowestPriority=True)
    return tool_view


def install(session, environment_oid, kabaret_context_oid):
    logger = logging.getLogger("maya_tools")
    log_handler = logging.StreamHandler(sys.stdout)
    log_handler.setFormatter(
        logging.Formatter("%(levelname)s: %(funcName)s -- %(message)s"))
    logger.addHandler(log_handler)

    DockableWidgetUIScript(session, environment_oid, kabaret_context_oid)


def install_env(tools=[]):
    global supa_tools_module_names

    supa_tools_module_names = existing_tools
    if tools:
        supa_tools_module_names = [
            tool for tool in existing_tools if tool in tools]
    for module_name in supa_tools_module_names:
        importlib.import_module("src.tools" + "." + module_name)


class ToolsView(MayaQWidgetDockableMixin, QWidget):

    def __init__(
            self, session, environment_oid, kabaret_context_oid, parent=None):
        super().__init__(parent)
        self._tools_tabs = None
        self._block_refresh = False
        self.setObjectName("Supa_Tools")
        self.setWindowTitle(self.objectName())
        self.session = session
        self.environment_oid = environment_oid
        self.context_oid = kabaret_context_oid
        self._build()

        # self.setWindowFlags(Qt.Tool)
        self.setAttribute(Qt.WA_DeleteOnClose, False)
        self.message_box = MessageBox("Status")

    def __del__(self):
        self.save_ui()

    def save_ui(self):

        settings = QSettings(parent=self)
        settings.setValue("supa_tools/showRepr", self.showRepr())

    def floatingChanged(self, isFloating):
        self.save_ui()

    def dockCloseEventTriggered(self):
        self.save_ui()

    def handle_dock_area_changed(self, area):
        default_size = 200
        if not area:
            self.setMaximumSize(default_size * 4, default_size * 4)
        elif area in (Qt.LeftDockWidgetArea, Qt.RightDockWidgetArea):
            self.setMaximumSize(default_size, 9999)
        else:
            self.setMaximumSize(9999, default_size)
        self.setMaximumSize(9999, 9999)

    def _build(self):
        main_widget = self
        layout = QVBoxLayout(self)
        main_widget.setLayout(layout)

        self._tools_tabs = ToolsTab(self, main_widget)
        self._tools_tabs.rebuild()

        layout.addWidget(self._tools_tabs)

        a = QAction("Refresh", self)
        a.setShortcut(QKeySequence(Qt.Key_F5))
        a.triggered.connect(self.refresh)
        self.addAction(a)

        self.allow_drag = False

        import importlib

        if self._block_refresh:
            return
        self._block_refresh = False

        for module in supa_tools_module_names:
            module_import_path = f"maya_tools.src.tools.{module}"
            print(f"Loading: {module_import_path}")
            try:
                importlib.import_module(module_import_path)
            except ImportError as e:
                print(f"Failed to load {module_import_path}: {e}")

        get_project_toolbox()

        if self._tools_tabs:
            self._tools_tabs.rebuild()
        self._block_refresh = False

    def refresh(self):
        remove_modules_from_packages(module_exceptions='supa_tools_install')
        get_project_toolbox()

        if self._tools_tabs:
            self._tools_tabs.rebuild()

    def on_current_change(self):
        if self._tool_list.current_item():
            self._viewer.set_item(
                self._tool_list.current_item().category,
                self._tool_list.current_item().tool)
            self._viewer.show()
        else:
            self._viewer.reset()
            self._viewer.hide()

    def goto_request(self, oid):
        self._navigator.goto(oid, new_view=False)

    def wait_message(self, message):
        self.message_box.setIcon(self.message_box.Information)
        self.message_box.setText(message)
        self.message_box.setStandardButtons(QMessageBox.NoButton)
        self.message_box.resize(100, 40)
        self.message_box.show()

    def error_message(self, message):
        print(message)
        self.message_box.setIcon(self.message_box.Critical)
        self.message_box.setText(message)
        self.message_box.setStandardButtons(QMessageBox.Ok)
        self.message_box.exec_()

    def _run_tool(self, tool):
        try:
            tool.run(self.session, self.environment_oid, self.context_oid)
        except Exception as e:
            self.error_message(e)
            raise
        self.message_box.hide()

    def run_tool(self, tool):
        self.wait_message("Processing...")
        QTimer.singleShot(20, lambda _tool=tool: self._run_tool(_tool))

    def show_action_dialog(self, action_oid):
        pass
