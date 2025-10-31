# Standard Libraries
import traceback

# Maya
from maya import cmds

# Core
from smks_core.src.qt.observer_pattern import connect_signals_to_slots

# Maya Tools
from .registry import ToolboxRegistry
from .utils import remove_modules_from_packages
from .view.tools_view import ToolsView
from .view.workspaces import tab_workspace


class MayaToolsController:
    TOOL_WIDTH = 300

    def __init__(self, session, environment_oid, kabaret_context_oid):
        self._registry = None
        self._view = None
        self._view_default_name = 'Supa_Tools'

        self._session = session
        self._environment_oid = environment_oid
        self._kabaret_context_oid = kabaret_context_oid

    # region Properties
    @property
    def session(self):
        return self._session

    @property
    def environment_oid(self):
        return self._environment_oid
    @property
    def kabaret_context_oid(self):
        return self._kabaret_context_oid

    @property
    def registry(self) -> ToolboxRegistry:
        return self._registry

    @property
    def view(self) -> ToolsView:
        return self._view

    @property
    def view_name(self):
        print(f'Getting view_name from view: {self.view}...')
        return self.view.objectName()
    # endregion

    # region Public Methods
    def install_tools(self):
        print('Installing tools...')
        self._initialize_registry_and_view()
        print(f'Emitting signal from {self.view}...6')
        self.view.refresh_clicked.emit()
    # endregion

    # region Private Methods
    def _add_view_tabs_from_registry(self, registry: ToolboxRegistry):
        """
        Ask the view to remove all of its tabs and recreate them
        Returns:
        """
        print('Adding view tabs from registry...')
        for toolbox_name, tools in registry.tools.items():
            self.view.add_tools_tab(toolbox_name, tools)

    def _dock_view_old(self):
        print(f'Docking view: {self.view}...')
        # Nuke workspaceControl
        workspace_control = f'{self.view_name}WorkspaceControl'
        # Defer docking commands so Maya has time to create the
        # workspaceControl
        cmds.evalDeferred(lambda: tab_workspace(workspace_control),
                          lowestPriority=True)

    def _dock_view(self):
        print(f'Docking view: {self.view}...')
        workspace_control = f"{self.view_name}WorkspaceControl"

        def _do_tab():
            # ensure workspace control is tabbed
            tab_workspace(workspace_control)

            from maya import OpenMayaUI as omui
            from shiboken2 import wrapInstance, getCppPointer
            from qtpy import QtWidgets

            ptr = omui.MQtUtil.findControl(workspace_control)
            if not ptr:
                print(
                    f"⚠️ Could not find workspace control: {workspace_control}")
                return

            # Maya's control is a QWidget we can wrap
            dock_widget = wrapInstance(int(ptr), QtWidgets.QWidget)

            # Try to find the actual ToolsView instance inside that dock
            # Option A: search by class
            tools_view = None
            try:
                from maya_tools.src.tools.view.tools_view import ToolsView
                tools_view = dock_widget.findChild(ToolsView)
            except Exception:
                tools_view = None

            # Option B: fallback to any child matching some property/name
            if tools_view is None:
                # search all children for something that looks like your view
                for c in dock_widget.findChildren(QtWidgets.QWidget):
                    # you can use objectName or other heuristics
                    if c.objectName() == self._view_default_name or c.metaObject().className().endswith(
                            "ToolsView"):
                        tools_view = c
                        break

            # If found, update the reference; otherwise keep dock_widget as the known parent
            if tools_view:
                print(
                    f"🔹 Found ToolsView inside dock: {tools_view} (updating self._view)")
                self._view = tools_view
            else:
                print(
                    "⚠️ ToolsView instance not found inside dock widget — keeping dock_widget as self._view")
                self._view = dock_widget

            # Reconnect signals now that we have the real live wrapper
            try:
                # either reconnect using stored mapping or explicit connection
                self._signals_to_slots = {
                    self.view.refresh_clicked: self._refresh_view}
                connect_signals_to_slots(self._signals_to_slots)
                print("✅ Signals reconnected.")
            except Exception as e:
                # safe fallback
                try:
                    self.view.refresh_clicked.connect(self._refresh_view)
                    print("✅ refresh_clicked connected (fallback).")
                except Exception:
                    print("❌ Failed to connect refresh_clicked:", e)

            print(f"Final self.view inside deferred: {self._view}")

        # schedule it and return nothing — the deferred callback will update self._view
        cmds.evalDeferred(_do_tab, lowestPriority=True)
        return None

    def _delete_view(self):
        workspace_control = f'{self._view_default_name}WorkspaceControl'
        if cmds.workspaceControl(workspace_control, q=True, exists=True):
            print(f"Deleting dock tab: {workspace_control}")
            cmds.deleteUI(workspace_control)
        self._view = None

    def _initialize_registry(self):
        print('Initializing registry...')
        self._registry = ToolboxRegistry()

    def _initialize_view(self):
        """
        Build view, dock it and connect signals to slots.
        Returns:
            Newly created view
        """
        print('Initializing view...')
        self._view = ToolsView(self._view_default_name,
                               self.session,
                               self.environment_oid,
                               self.kabaret_context_oid)
        print(f'view: {self.view}')

        self._add_view_tabs_from_registry(self.registry)

        # show the widget (creates workspaceControl asynchronously)
        self.view.show(dockable=True, area='right', floating=False,
                       width=self.TOOL_WIDTH)

        print(f'self.view (before docking: {self.view}')

        self._view = self._dock_view()

        print(f'self.view (after docking: {self.view}')

        self.view.refresh_clicked.connect(self._refresh_view)

        print(f'Initialized view: {self.view}')
        return self.view

    def _initialize_registry_and_view(self):
        if self._view:
            self._delete_view()

        self._initialize_registry()
        self._initialize_view()
        print(f'Emitting signal from {self.view}...5')
        self.view.refresh_clicked.emit()

    def _refresh_view(self):
        """"""
        print('Refreshing view...')
        remove_modules_from_packages(module_exceptions='maya_tools_install')
        try:
            self._initialize_registry_and_view()
        except Exception as e:
            traceback.print_exc()
            print(f'Unable to refresh view: {e}')
