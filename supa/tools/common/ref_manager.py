"""fix_skin Module."""
from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool  import AMTool

print 'Yo'
class RefManager(AMTool):
    """
    <p><h3>Ref Manager</h3></p>

    Provides Tools to manager references and easily switch assets.
    """

    def __init__(self, toolbox):
        """Constructor."""
        super(RefManager, self).__init__(toolbox)

    def title(self):
        """Tool Title."""
        return 'Ref Manager'

    def icon(self):
        """Tool Icon."""
        return "checklist"

    def color(self):
        """Label Color."""
        return 55, 220, 55

    def run(self, session, environment, context_oid):
        """Run Tool."""
        super(RefManager, self).run(session, environment, context_oid)
        from supa.tools.lib.py_tools.ui.blocs import references_ui
        reload(references_ui)
        my_ui = references_ui.ReferencesUi()
        my_ui.show()
        print "Done"

RefManager(get_toolbox_for(__file__))
