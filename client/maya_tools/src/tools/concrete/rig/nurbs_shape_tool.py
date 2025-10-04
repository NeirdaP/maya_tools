"""fix_skin Module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class NurbsShapesTool(AMTool):
    """
    <p>
    <h3>Shape Tools Dialog</h3>
    <br>
    <b><i>
    Shape concrete dialog
    </i></b>
    </p>
    """
    _icon_name = "shapes"
    _facade = None

    def title(self):
        """Tool Title."""
        return 'Shape Tools'

    def color(self):
        """Label Color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run Tool."""
        super().run()
        from maya_tools.src.lib.py_tools.features.shape_tools.facade import (
            ShapeToolFacade)
        self._facade = ShapeToolFacade()
        self._facade.run()
