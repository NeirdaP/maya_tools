"""fix_skin Module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class PymonkAnimTool(AMTool):
    """
    <p>
    <h3>Pymonk Anim Tool</h3>
    <br>
    <b><i>
    Supamonks Pymonk Anim Tools Interface
    </i></b>
    </p>
    """
    _icon_name = "pymonk"
    controller = None

    def title(self):
        """Tool Title."""
        return 'Pymonk Anim Tool'

    def color(self):
        """Label Color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run Tool."""
        from pymonk.src.api.run import run_pymonk_anim
        self.controller = run_pymonk_anim()
