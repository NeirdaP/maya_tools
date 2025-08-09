"""Guides Dialog tool module."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class GuideDialog(AMTool):
    """
    <p><h3>Guides<br></h3>
    <b><i>Select destination items and a source item last.</i></h3></p>
    """
    def title(self):
        return 'Guides'

    def icon(self):
        return "guides_dialog"

    def color(self):
        return self.get_color('yellow')
        # return 100, 240, 100

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from smks_core.src.qt.dialogs import guides_dialog
        ui = guides_dialog.GuidesWidget()
        ui.show()


GuideDialog(get_toolbox_for(__file__))
