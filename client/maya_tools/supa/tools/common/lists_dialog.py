"""List dialog module."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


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
        super().__init__(toolbox)
        self.dialog = None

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
        super().run(session, environment, context_oid)
        from smks_core.src.qt.dialogs import lists_dialog
        self.dialog = lists_dialog.ListsWidget()
        self.dialog.show()


ListsDialog(get_toolbox_for(__file__))
