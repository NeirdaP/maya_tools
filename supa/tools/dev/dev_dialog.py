"""Display Dialog tool module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class DevDialog(AMTool):
    """
    <p>
    <h3>Dev Dialog</h3>
    <br>
    <b><i>
    Open a toolbox to help with python module management:
    <br>
    - List address of different Supamonks packages
    <br>
    </b></i>
    </p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(DevDialog, self).__init__(toolbox)
        self._model = None
        self.ui = None

    def title(self):
        """Define title."""
        return 'Dev'

    def icon(self):
        """Define icon."""
        return "dev_dialog"

    def color(self):
        """Define color."""
        return self.get_color('green')
        # return 240, 220, 0

    # @property
    # def models(self):
    #     if not self._model:
    #         from supa.lib.py_tools.qt.dialogs import display_dialog
    #         self._model = display_dialog.DisplayDialogModel()
    #     return self._model

    def run(self, session, environment, context_oid):
        """Run tool."""
        super().run(session, environment, context_oid)
        from supa.lib.py_tools.qt.dialogs.dev_dialog import DevDialog

        self.ui = DevDialog()
        self.ui.show()


DevDialog(get_toolbox_for(__file__))
