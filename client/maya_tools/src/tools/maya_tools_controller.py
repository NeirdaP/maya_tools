# Standard Libraries
import traceback

# Maya
from maya import OpenMayaUI as omui
import maya.cmds as cmds

# Qtpy
from qtpy.QtWidgets import QWidget

# Core - Utils
from smks_core.src.smks_utils.linguistics.english.enums import Side

# Core - Qt
from smks_core.src.qt.utils import get_wrap_instance
from smks_core.src.qt.observer_pattern import connect_signals_to_slots

wrapInstance = get_wrap_instance()

# Maya Tools
from .registry import ToolboxRegistry
from .utils import remove_modules_from_packages
from .view.tools_view import ToolsView
from smks_core.src.maya.ui.utils import tab_workspace


class MayaToolsController:
    TOOL_WIDTH = 300
    VIEW_DEFAULT_NAME = 'Maya_Tools'
    WORKSPACE_CONTROL_SUFFIX = 'WorkspaceControl'

    def __init__(self, session=None, environment_oid=None,
                 kabaret_context_oid=None):
        self._registry = None
        self._view = None

        # Kabaret specific, deprecated arguments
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
    def view_default_name(self) -> str:
        return self.VIEW_DEFAULT_NAME

    @property
    def workspace_control_default_name(self) -> str:
        return f'{self.view_default_name}{self.WORKSPACE_CONTROL_SUFFIX}'

    @property
    def view_name(self) -> str:
        return self.view.objectName()

    @property
    def workspace_control_name(self) -> str:
        return f'{self.view_name}{self.WORKSPACE_CONTROL_SUFFIX}'
    # endregion

    # region Public Methods
    def install_tools(self):
        self._initialize_registry_and_view()

    def uninstall_tools(self):
        self._delete_view()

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
        workspace_control = self.workspace_control_name

        def _do_tab():
            # 1. Check if the control still exists before touching it
            if not cmds.workspaceControl(workspace_control, q=True,
                                         exists=True):
                return

            # ensure workspace control is tabbed
            tab_workspace(workspace_control)

            ptr = omui.MQtUtil.findControl(workspace_control)
            if not ptr:
                return

            # Maya's control is a QWidget we can wrap
            dock_widget = wrapInstance(int(ptr), QWidget)

            # Try to find the actual ToolsView instance inside that dock
            # Option A: search by class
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
                    if any([c.objectName() == self.view_default_name,
                            c.metaObject().className().endswith(
                                    view_class.__name__)]):
                        tools_view = c
                        break

            if tools_view:  # If found, update the reference;
                self._view = tools_view
            else:  # otherwise keep dock_widget as the known parent.
                self._view = dock_widget

            # Reconnect signals now that we have the real live wrapper
            self._signals_to_slots = {
                self.view.refresh_clicked: self._refresh_view}
            connect_signals_to_slots(self._signals_to_slots)

            # set MayaTools tab as active
            cmds.workspaceControl(workspace_control, edit=True, restore=True)

        # schedule the tabbing
        cmds.evalDeferred(_do_tab, lowestPriority=True)

    def _delete_view(self):
        workspace_control = self.workspace_control_default_name

        # 1. Explicitly save the UI state BEFORE we destroy anything
        if self._view is not None:
            try:
                self._view.save_ui()
            except Exception as e:
                print(f"[!] Failed to save UI state: {e}")

        # 2. Destroy the Maya Workspace Control
        if cmds.workspaceControl(workspace_control, q=True, exists=True):
            print(f"Deleting dock tab: {workspace_control}")
            cmds.deleteUI(workspace_control, control=True)

        # 3. Destroy the underlying Qt object
        if self._view is not None:
            try:
                self._view.setParent(None)
                self._view.deleteLater()
            except Exception as e:
                print(f"[!] Failed to delete view safely: {e}")
            finally:
                self._view = None

    def _initialize_view(self):
        """
        Build view, dock it and connect signals to slots.
        Returns:
            Newly created view
        """
        self._view = ToolsView(self.view_default_name,
                               self.session,
                               self.environment_oid,
                               self.kabaret_context_oid)

        self._add_view_tabs_from_registry(self.registry)

        # show the widget (creates workspaceControl asynchronously)
        self.view.show(dockable=True, area=Side.RIGHT, floating=False,
                       width=self.TOOL_WIDTH)

        # self._view = self._dock_view()
        self._dock_view()

    def _initialize_registry_and_view(self):
        # Unconditionally attempt to delete the view.
        # Maya's UI exists globally, even if self._view is None in this
        # instance.
        self._delete_view()

        self._registry = ToolboxRegistry()  # Initialize registry
        self._initialize_view()

    def _refresh_view(self):
        """"""
        stored_tab_index = self.view.get_current_tab()
        remove_modules_from_packages(module_exceptions='maya_tools_install')
        try:
            self._initialize_registry_and_view()
            self.view.set_tab_index(stored_tab_index)
        except Exception as e:
            traceback.print_exc()
            print(f'Unable to refresh view: {e}')
