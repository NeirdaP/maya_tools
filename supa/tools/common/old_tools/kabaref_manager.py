"""fix_skin Module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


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
        return self.get_color('red')
        # return 200, 50, 50

    def run(self, session, environment, context_oid):
        """Run Tool."""
        super(KabarefManager, self).run(session, environment, context_oid)
        from supa.lib.py_tools.qt.dialogs import kabaref_dialog
        my_ui = kabaref_dialog.KabarefDialog()
        my_ui.show()
        print("Done")


KabarefManager(get_toolbox_for(__file__))
