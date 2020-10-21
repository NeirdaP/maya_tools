"""Display Dialog tool module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class DisplayDialog(AMTool):
    """
    <p>
    <h3>Display Dialog</h3>
    <br>
    <b><i>
    Open a toolbox to help with item's shape display managment such as:
    <br>
    - Scale adjustment
    <br>
    - Color adjustment
    <br>
    - Disply overrride mode
    <br>
    -joint orient axes display
    </b></i>
    </p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(DisplayDialog, self).__init__(toolbox)
        self._model = None
        self.ui = None

    def title(self):
        """Define title."""
        return 'Display'

    def icon(self):
        """Define icon."""
        return "display_dialog"

    def color(self):
        """Define color."""
        return self.get_color('yellow')
        # return 240, 220, 0

    @property
    def model(self):
        if not self._model:
            from supa.lib.py_tools.qt.dialogs import display_dialog
            self._model = display_dialog.DisplayDialogModel()
        return self._model

    def run(self, session, environment, context_oid):
        """Run tool."""
        super(DisplayDialog, self).run(session, environment, context_oid)
        from supa.lib.py_tools.qt.dialogs import display_dialog
        self.ui = display_dialog.DisplayDialog(self.model)
        self.ui.show()


DisplayDialog(get_toolbox_for(__file__))
