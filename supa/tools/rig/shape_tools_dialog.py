"""fix_skin Module."""

from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class ShapeToolsDialog(AMTool):
    """
    <p>
    <h3>Shape Tools Dialog</h3>
    <br>
    <b><i>
    Shape tools dialog
    </i></b>
    </p>
    """

    def __init__(self, toolbox):
        """Constructor."""
        super(ShapeToolsDialog, self).__init__(toolbox)
        self._model = None
        self._view = None
        self._controller = None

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
        import warnings
        from supa.lib.py_tools.features.shape_tools.shape_tools_model import (
            ShapeToolsModel as Model)
        from supa.lib.py_tools.features.shape_tools.shape_tools_dialog import (
            ShapeToolsDialog as View)
        from supa.lib.py_tools.features.shape_tools.shape_tools_controller \
            import ShapeToolsController as Controller
        from supa.lib.py_tools.qt.exceptions import UserCancelledWarning

        warnings.filterwarnings("ignore", category=UserCancelledWarning)
        self._model = Model()
        self._view = View()
        self._controller = Controller(model=self._model, view=self._view)
        self._controller.set_controller()
        self._controller.show_view()


ShapeToolsDialog(get_toolbox_for(__file__))
