from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class Guides(AMTool):
    """
    <p><h3>Guides<br></h3>
    <b><i>Select destination items and a source item last.</i></h3></p>
    """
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
        from supa.lib.py_tools.ui.blocs import guides_ui
        ui = guides_ui.GuidesUi()
        ui.show()


Guides(get_toolbox_for(__file__))
