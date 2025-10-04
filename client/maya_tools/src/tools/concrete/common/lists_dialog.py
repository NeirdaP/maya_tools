"""List dialog module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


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
    _icon_name = "attributes"
    dialog = None

    def title(self):
        """Tool Title."""
        return 'Lists Dialog'

    def color(self):
        """Label Color."""
        return self.ToolColor.GREEN

    def run(self):
        """Run Tool."""
        super().run()
        from smks_core.src.qt.dialogs import lists_dialog
        self.dialog = lists_dialog.ListsWidget()
        self.dialog.show()
