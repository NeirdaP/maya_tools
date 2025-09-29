"""fix_skin Module."""
from maya_tools.src.services.constants import ToolColor
from maya_tools.src.tools import get_toolbox_for
from maya_tools.src.tools.am_tool import AMTool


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
    controller = None

    def title(self):
        """Tool Title."""
        return 'Pymonk Anim Tool'

    def icon(self):
        """Tool Icon."""
        return "pymonk"

    def color(self):
        """Label Color."""
        return self.ToolColor.YELLOW

    def run(self, session, environment, context_oid):
        """Run Tool."""
        from pymonk.src.api import run_pymonk_anim
        self.controller = run_pymonk_anim()


PymonkAnimTool(get_toolbox_for(__file__))
