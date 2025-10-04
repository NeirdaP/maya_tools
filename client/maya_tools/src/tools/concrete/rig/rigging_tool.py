"""Actorize Tool."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class RiggingTool(AMTool):
    """
    <p><h3>Rigging Panel</h3>
    <b><i>Show a rigging concrete interface</i></b></p>
    """
    facade = None

    def title(self):
        """Define title."""
        return 'Rigging'

    @property
    def icon_name(self):
        """Define icon."""
        return "rigging_dialog"

    def color(self):
        """Define color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run tool."""
        super().run()
        from maya_tools.src.lib.py_tools.features.rigging_dialog.rigging_tool import (
            RiggingToolFacade)
        self.facade = RiggingToolFacade()
        self.facade.run()
