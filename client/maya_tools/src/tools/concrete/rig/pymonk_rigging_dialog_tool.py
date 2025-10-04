"""Pymonk Panel Module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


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
    _icon_name = "pymonk_yellow"
    _model = None
    _view = None
    _controller = None

    def title(self):
        """Tool Title."""
        return 'Pymonk'

    def color(self):
        """Label Color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run Tool."""
        from pymonk.src.api.run import run_pymonk
        run_pymonk()
