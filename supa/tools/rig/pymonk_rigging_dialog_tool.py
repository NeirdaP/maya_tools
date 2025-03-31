"""Pymonk Panel Module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class PymonkRiggingDialogTool(AMTool):
    """
    <p>
    <h3>Pymonk Panel</h3>
    <br>
    <b><i>
    Supamonks Python Autorig
    </i></b>
    </p>
    """

    def __init__(self, toolbox):
        """Constructor."""
        super().__init__(toolbox)
        self._model = None
        self._view = None
        self._controller = None

    def title(self):
        """Tool Title."""
        return 'Pymonk'

    def icon(self):
        """Tool Icon."""
        return "pymonk_yellow"

    def color(self):
        """Label Color."""
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        """Run Tool."""
        from supa.lib.py_tools.features.pymonk.run import run_pymonk
        run_pymonk()


PymonkRiggingDialogTool(get_toolbox_for(__file__))
