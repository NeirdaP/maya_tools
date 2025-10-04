"""Display Dialog tool module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class DisplayDialogTool(AMTool):
    """
    <p>
    <h3>Display Dialog</h3>
    <br>
    <b><i>
    Open a toolbox to help with item's shape display management such as:
    <br>
    - Scale adjustment
    <br>
    - Color adjustment
    <br>
    - Display override mode
    <br>
    -joint orient axes display
    </b></i>
    </p>
    """
    _icon_name = "display_dialog"
    _facade = None

    def title(self):
        """Define title."""
        return 'Display'

    def color(self):
        """Define color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run tool."""
        super().run()
        from smks_core.api.display_tool.display_facade import DisplayToolFacade
        self._facade = DisplayToolFacade()
        self._facade.run()
