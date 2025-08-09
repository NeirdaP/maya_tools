"""Skinning Dialog tool module."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class SkinningDialogTool(AMTool):
    """
    <p><h3>Skinning Dialog</h3>
    <b><i>Show a skinning tools interface</i></b></p>
    """
    _controller = None

    def title(self):
        """Define title."""
        return 'Skinning'

    def icon(self):
        """Define icon."""
        return "skinning_dialog"

    def color(self):
        """Define color."""
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        """Run tool."""
        super().run(session, environment, context_oid)
        from maya_tools.supa.lib.py_tools.features.skinning_panel.api import (
            run_skinning_panel)
        self._controller = run_skinning_panel()


SkinningDialogTool(get_toolbox_for(__file__))
