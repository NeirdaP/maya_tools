"""Display Dialog tool module."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class DisplayDialog(AMTool):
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
    _model = None
    ui = None

    def title(self):
        """Define title."""
        return 'Display'

    def icon(self):
        """Define icon."""
        return "display_dialog"

    def color(self):
        """Define color."""
        return self.get_color('yellow')

    @property
    def model(self):
        if not self._model:
            from smks_core.src.qt.dialogs import display_dialog
            self._model = display_dialog.DisplayDialogModel()
        return self._model

    def run(self, session, environment, context_oid):
        """Run tool."""
        super().run(session, environment, context_oid)
        from smks_core.src.qt.dialogs import display_dialog
        self.ui = display_dialog.DisplayWidget(self.model)
        self.ui.show()


DisplayDialog(get_toolbox_for(__file__))
