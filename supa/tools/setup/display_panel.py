"""Actorize Tool."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class DisplayPanel(AMTool):
    """
    <p>
    <h3>Shape Aspect Widget</h3>
    <br>
    <b><i>
    Resize selected item's shape and adjust its Display Settings.
    </b></i>
    </p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(DisplayPanel, self).__init__(toolbox)
        self._model = None
        self.ui = None

    def title(self):
        """Define title."""
        return 'Display Pl'

    def icon(self):
        """Define icon."""
        return "display_panel"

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
        super(DisplayPanel, self).run(session, environment, context_oid)
        from supa.lib.py_tools.qt.dialogs import display_dialog
        self.ui = display_dialog.DisplayDialog(self.model)
        self.ui.show()


DisplayPanel(get_toolbox_for(__file__))
