"""fix_skin Module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class PycoeurPanel(AMTool):
    """
    <p>
    <h3>Pycoeur Panel</h3>
    <br>
    <b><i>
    Supamonks Pymonk Picker Interface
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
        return 'Pycoeur'

    def icon(self):
        """Tool Icon."""
        return "pycoeur"

    def color(self):
        """Label Color."""
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        """Run Tool."""
        import warnings
        from supa.lib.py_tools.features.pymonk.models.pymonk_model import \
            PymonkModel
        from supa.lib.py_tools.features.pymonk.views.main_pycoeur_window import (
            MainPycoeurWindow)
        from supa.lib.py_tools.features.pymonk.controllers.pycoeur_main_controller import PycoeurMainController
        from supa.lib.py_tools.qt.exceptions import UserCancelledWarning

        warnings.filterwarnings("ignore", category=UserCancelledWarning)
        self._model = PymonkModel()
        self._view = MainPycoeurWindow()
        self._controller = PycoeurMainController(model=self._model,
                                                 view=self._view)
        self._controller.set_controller()
        self._controller.show_view(dockable=True)


PycoeurPanel(get_toolbox_for(__file__))
