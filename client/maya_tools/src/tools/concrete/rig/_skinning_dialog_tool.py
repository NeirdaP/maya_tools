"""Skinning Dialog tool module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class SkinningDialogTool(AMTool):
    """
    <p><h3>Skinning Dialog</h3>
    <b><i>Show a skinning concrete interface</i></b></p>
    """
    _icon_name = "skinning_dialog"
    _controller = None

    def title(self):
        """Define title."""
        return 'Skinning'

    def color(self):
        """Define color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run tool."""
        super().run()
        from maya_tools.src.lib.py_tools.features.skinning_panel.api import (
            run_skinning_panel)
        self._controller = run_skinning_panel()
