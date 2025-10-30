import traceback

from maya import cmds

from maya_tools.src.tools import ToolboxRegistry
from maya_tools.src.tools.utils import remove_modules_from_packages
from maya_tools.src.tools.view.shelves import add_supa_tools_shelf
from maya_tools.src.tools.view.tools_view import ToolsView
from maya_tools.src.tools.view.workspaces import tab_workspace
from smks_core.src.qt.observer_pattern import connect_signals_to_slots


class MayaToolsController:
    TOOL_WIDTH = 300

    def __init__(self, registry: ToolboxRegistry, view: ToolsView):
        self._registry = registry
        self._view = view

        self._signals_to_slots = {view.refresh_clicked: self._refresh_view,
                                  view.rebuild_clicked: self._rebuild,
                                  }
        connect_signals_to_slots(self._signals_to_slots)

    # region Properties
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
    def run(self):
        add_supa_tools_shelf()
        self.view.build()

        self._rebuild()

        # show the widget (creates workspaceControl asynchronously)
        self.view.show(dockable=True, area='right', floating=False,
                       width=self.TOOL_WIDTH)

        self._dock_view()
    # endregion

    # region Private Methods
    def _rebuild(self):
        """
        Ask the view to remove all of its tabs and recreate them
        Returns:

        """
        self.view.remove_all_tabs()
        self.registry.reset_tools()

        print('Rebuilding view...')
        for toolbox_name, tools in self.registry.tools.items():
            self.view.add_tab(toolbox_name, tools)

    def _dock_view(self):
        # Nuke workspaceControl
        workspace_control = f'{self.view_name}WorkspaceControl'
        # Defer docking commands so Maya has time to create the
        # workspaceControl
        cmds.evalDeferred(lambda: tab_workspace(workspace_control),
                          lowestPriority=True)

    def _refresh_view(self):
        """"""
        print('Refreshing view...')
        remove_modules_from_packages(module_exceptions='maya_tools_install')
        try:
            self._rebuild()
        except Exception:
            traceback.print_exc()
            raise

        # def load_tool_items(self):
        #     for tool in self.concrete:
        #         try:
        #             tool_btn = ToolItem(self, tool)
        #         except Exception as e:
        #             print(f'Warning: {e}')
        #             import traceback
        #             traceback.print_exc()
        #         else:
        #             self.flowLayout.addWidget(tool_btn)

    # def rebuild(self):
    #     self.view.remove_all_tabs()
    #
    #     for toolbox_name, toolbox in sorted(
    #             self.registry.get_tools(),
    #             key=lambda x: index_of_toolbox(x[0])):
    #         self.view.add_tab(toolbox_name, toolbox)
    # endregion
