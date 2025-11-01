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
        return self.view.objectName()
    # endregion

    # region Public Methods
    def install_tools(self):
        print('Installing tools...')
        self._initialize_registry_and_view()
    # endregion

    # region Private Methods
    def _add_view_tabs_from_registry(self, registry: ToolboxRegistry):
        """
        Ask the view to remove all of its tabs and recreate them
        Returns:
        """
        for toolbox_name, tools in registry.tools.items():
            self.view.add_tools_tab(toolbox_name, tools)

    def _dock_view(self):
        workspace_control = f"{self.view_name}WorkspaceControl"

        def _do_tab():
            # ensure workspace control is tabbed
            tab_workspace(workspace_control)

            from maya import OpenMayaUI as omui
            from shiboken2 import wrapInstance
            from qtpy.QtWidgets import QWidget

            ptr = omui.MQtUtil.findControl(workspace_control)
            if not ptr:
                return

            # Maya's control is a QWidget we can wrap
            dock_widget = wrapInstance(int(ptr), QWidget)

            # Try to find the actual ToolsView instance inside that dock
            # Option A: search by class
            tools_view = None
            view_class = type(self._view)
            try:
                tools_view = dock_widget.findChild(view_class)
            except Exception:
                tools_view = None

            # Option B: fallback to any child matching some property/name
            if tools_view is None:
                # search all children for something that looks like your view
                for c in dock_widget.findChildren(QWidget):
                    # you can use objectName or other heuristics
                    if any([c.objectName() == self._view_default_name,
                            c.metaObject().className().endswith(
                                    view_class.__name__)]):
                        tools_view = c
                        break

            # If found, update the reference; otherwise keep dock_widget as
            # the known parent
            if tools_view:
                self._view = tools_view
            else:
                self._view = dock_widget

            # Reconnect signals now that we have the real live wrapper
            self._signals_to_slots = {
                self.view.refresh_clicked: self._refresh_view}
            connect_signals_to_slots(self._signals_to_slots)

        # schedule the tabbing
        cmds.evalDeferred(_do_tab, lowestPriority=True)

    def _delete_view(self):
        workspace_control = f'{self._view_default_name}WorkspaceControl'
        if cmds.workspaceControl(workspace_control, q=True, exists=True):
            print(f"Deleting dock tab: {workspace_control}")
            cmds.deleteUI(workspace_control)
        self._view = None

    def _initialize_registry(self):
        self._registry = ToolboxRegistry()

    def _initialize_view(self):
        """
        Build view, dock it and connect signals to slots.
        Returns:
            Newly created view
        """
        self._view = ToolsView(self._view_default_name,
                               self.session,
                               self.environment_oid,
                               self.kabaret_context_oid)

        self._add_view_tabs_from_registry(self.registry)

        # show the widget (creates workspaceControl asynchronously)
        self.view.show(dockable=True, area='right', floating=False,
                       width=self.TOOL_WIDTH)

        self._view = self._dock_view()

    def _initialize_registry_and_view(self):
        if self._view:
            self._delete_view()

        self._initialize_registry()
        self._initialize_view()
        self.view.refresh_clicked.emit()

    def _refresh_view(self):
        """"""
        remove_modules_from_packages(module_exceptions='maya_tools_install')
        try:
            self._initialize_registry_and_view()
        except Exception as e:
            traceback.print_exc()
            print(f'Unable to refresh view: {e}')
