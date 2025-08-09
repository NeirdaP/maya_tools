"""fix_skin Module."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class NurbsShapesTool(AMTool):
    """
    <p>
    <h3>Shape Tools Dialog</h3>
    <br>
    <b><i>
    Shape tools dialog
    </i></b>
    </p>
    """
    _facade = None

    def title(self):
        """Tool Title."""
        return 'Shape Tools'

    def icon(self):
        """Tool Icon."""
        return "shapes"

    def color(self):
        """Label Color."""
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        """Run Tool."""
        super().run(session, environment, context_oid)
        from maya_tools.supa.lib.py_tools.features.shape_tools.facade import (
            ShapeToolFacade)
        self._facade = ShapeToolFacade()
        self._facade.run()


NurbsShapesTool(get_toolbox_for(__file__))
