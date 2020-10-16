from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class GuidesPanel(AMTool):
    """
    <p><h3>Guides<br></h3>
    <b><i>Select destination items and a source item last.</i></h3></p>
    """
    def __init__(self, toolbox):
        super(GuidesPanel, self).__init__(toolbox)

    def title(self):
        return 'Guides Pl'

    def icon(self):
        return "guides_panel"

    def color(self):
        return self.get_color('yellow')
        # return 100, 240, 100

    def run(self, session, environment, context_oid):
        super(GuidesPanel, self).run(session, environment, context_oid)
        from supa.lib.py_tools.qt.dialogs import guides_dialog
        ui = guides_dialog.GuidesDialog()
        ui.show()


GuidesPanel(get_toolbox_for(__file__))
