"""fix_skin Module."""
from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class KabarefManager(AMTool):
    """
    <p><h3>Kabaref Manager</h3></p>

    Provides Tools to manage reference properties and easily switch assets.
    """

    def __init__(self, toolbox):
        """Constructor."""
        super(KabarefManager, self).__init__(toolbox)

    def title(self):
        """Tool Title."""
        return 'KabaRef'

    def icon(self):
        """Tool Icon."""
        return "kabaref"

    def color(self):
        """Label Color."""
        return 200, 50, 50

    def run(self, session, environment, context_oid):
        """Run Tool."""
        super(KabarefManager, self).run(session, environment, context_oid)
        from supa.tools.lib.py_tools.ui import kabaref_ui
        my_ui = kabaref_ui.KabarefUi()
        my_ui.show()
        print "Done"


KabarefManager(get_toolbox_for(__file__))
