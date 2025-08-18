"""Pymonk Panel Module."""
from maya_tools.src.tools import get_toolbox_for
from maya_tools.src.tools.am_tool import AMTool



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
    _model = None
    _view = None
    _controller = None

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
        from pymonk.src.api.run import run_pymonk
        run_pymonk()


PymonkRiggingDialogTool(get_toolbox_for(__file__))
