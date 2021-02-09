"""List dialog module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class ListsDialog(AMTool):
    """
    <p>
    <h3>Lists Dialog</h3>
    <br>
    <b><i>
    Compares two selection lists to find missmatching items.
    </i></b>
    </p>
    """

    def __init__(self, toolbox):
        """Constructor."""
        super(ListsDialog, self).__init__(toolbox)

    def title(self):
        """Tool Title."""
        return 'Lists Dialog'

    def icon(self):
        """Tool Icon."""
        return "attributes"

    def color(self):
        """Label Color."""
        return self.get_color('green')

    def run(self, session, environment, context_oid):
        """Run Tool."""
        super(ListsDialog, self).run(session, environment, context_oid)
        from supa.lib.py_tools.qt.dialogs import lists_dialog
        self.dialog = lists_dialog.ListsDialog()
        self.dialog.show()


ListsDialog(get_toolbox_for(__file__))
