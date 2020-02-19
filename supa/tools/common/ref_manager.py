"""fix_skin Module."""
from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool

print '(module) {}'.format(__name__)


class RefManager(AMTool):
    """
    <p><h3>Ref Manager</h3></p>

    Provides Tools to manage reference properties and easily switch assets.
    """

    def __init__(self, toolbox):
        """Constructor."""
        super(RefManager, self).__init__(toolbox)

    def title(self):
        """Tool Title."""
        return 'Ref Manager'

    def icon(self):
        """Tool Icon."""
        return "reference"

    def color(self):
        """Label Color."""
        return 255, 255, 0

    def run(self, session, environment, context_oid):
        """Run Tool."""
        super(RefManager, self).run(session, environment, context_oid)
        from supa.tools.lib.py_tools.ui import references_ui
        my_ui = references_ui.ReferencesUi()
        my_ui.show()
        print "Done"


RefManager(get_toolbox_for(__file__))
