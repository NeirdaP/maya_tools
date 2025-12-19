from maya_tools.src.tools.abstract.am_tool import AMTool


class LockNodes(AMTool):
    """
    <p><h3>
    Lock selected nodes.
    </h3></p><br>
    """
    _icon_name = "lock"

    def color(self):
        return self.ToolColor.RED

    def run(self):
        super().run()

        from smks_core.src.maya.core.nodes.lock_utils import lock_nodes
        from smks_core.src.pymel.core.nodes.selection import get_selected_items
        lock_nodes(get_selected_items(), True)
