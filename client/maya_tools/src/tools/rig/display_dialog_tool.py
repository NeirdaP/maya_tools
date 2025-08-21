"""Display Dialog tool module."""
from maya_tools.src.tools import get_toolbox_for
from maya_tools.src.tools.am_tool import AMTool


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
    _facade = None

    def title(self):
        """Define title."""
        return 'Display'

    def icon(self):
        """Define icon."""
        return "display_dialog"

    def color(self):
        """Define color."""
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        """Run tool."""
        super().run(session, environment, context_oid)
        from smks_core.api.display_tool.display_facade import DisplayToolFacade
        self._facade = DisplayToolFacade()
        self._facade.run()


DisplayDialogTool(get_toolbox_for(__file__))
