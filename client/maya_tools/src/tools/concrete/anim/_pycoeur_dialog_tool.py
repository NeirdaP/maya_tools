"""fix_skin Module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class PycoeurDialogTool(AMTool):
    """
    <p>
    <h3>Pycoeur Panel</h3>
    <br>
    <b><i>
    Supamonks Pymonk Picker Interface
    </i></b>
    </p>
    """
    _icon_name = "pycoeur"

    _model = None
    _view = None
    _controller = None

    def title(self):
        """Tool Title."""
        return 'Pycoeur'

    def color(self):
        """Label Color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run Tool."""
        import warnings
        from pymonk.src.view_models.pymonk_model import PymonkModel
        from pymonk.src.views.pycoeur_maya_widget import PycoeurMayaWidget
        from pymonk.src.controllers.pycoeur_main_controller import (
            PycoeurMainController)
        from smks_core.src.exceptions import UserCancelledWarning

        warnings.filterwarnings("ignore", category=UserCancelledWarning)
        self._model = PymonkModel()
        self._view = PycoeurMayaWidget()
        self._controller = PycoeurMainController(model=self._model,
                                                 view=self._view)
        self._controller.set_controller()
        self._controller.show_view(dockable=True)
