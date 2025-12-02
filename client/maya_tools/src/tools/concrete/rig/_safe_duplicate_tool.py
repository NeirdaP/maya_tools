"""Actorize Tool."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class SafeDuplicateTool(AMTool):
    """
    <p><h3>Safe Duplicate<br></h3>
    <b><i>Create a safe duplicate for each selected transform.</i></b></p>
    """
    _icon_name = "safe_duplicate"

    def title(self):
        """Define title."""
        return "S Duplicate"

    def color(self):
        """Define color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run tool."""
        super().run()
        from smks_core.src.pymel.core.nodes.selection import (
            get_selected_deformables)
        from smks_core.src.pymel.core.nodes.safe_duplicate import (
            safe_duplicates)
        safe_duplicates(get_selected_deformables())
