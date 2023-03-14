"""fix_skin Module."""

from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class PymonkPanel(AMTool):
    """
    <p>
    <h3>Pymonk Panel</h3>
    <br>
    <b><i>
    Supamonks Python Autorig (Not fully implemented yet)
    </i></b>
    </p>
    """

    def __init__(self, toolbox):
        """Constructor."""
        super(PymonkPanel, self).__init__(toolbox)
        self._model = None
        self._view = None
        self._controller = None

    def title(self):
        """Tool Title."""
        return 'Pymonk Pl'

    def icon(self):
        """Tool Icon."""
        return "pymonk_yellow"

    def color(self):
        """Label Color."""
        return self.get_color('gray')
        # return 240, 220, 0

    def run(self, session, environment, context_oid):
        """Run Tool."""
        # from supa.lib.py_tools.features.pymonk.model import Model
        # from supa.lib.py_tools.features.pymonk.controller import Controller
        #
        # initialize_model = True
        # if not self.model or initialize_model:
        #     self.model = Model()
        # new_controller = Controller(self.model)
        # new_controller.fire_view()
        from supa.lib.py_tools.features.pymonk.model import PymonkModel
        from supa.lib.py_tools.features.pymonk.view.pymonk_view import View
        from supa.lib.py_tools.features.pymonk.controller.pymonk_controller \
            import PymonkController

        self._model = PymonkModel()
        self._view = View()
        self._controller = PymonkController(model=self._model, view=self._view)
        self._controller.set_controller()
        self._controller.show_view()


PymonkPanel(get_toolbox_for(__file__))
