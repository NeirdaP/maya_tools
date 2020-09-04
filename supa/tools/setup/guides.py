from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class Guides(AMTool):
    """<p><h3>Select destination items and a source item last.</h3></p><br>"""
    def __init__(self, toolbox):
        super(Guides, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "guide"

    def color(self):
        return 100, 240, 100

    def run(self, session, environment, context_oid):
        super(Guides, self).run(session, environment, context_oid)
        from supa.tools.lib.py_tools.ui.blocs import guides_ui
        ui = guides_ui.GuidesUi()
        ui.show()


Guides(get_toolbox_for(__file__))
