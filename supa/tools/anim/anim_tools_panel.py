"""fix_skin Module."""
from supa.lib.py_tools.features.pymonk.controllers.view_controllers.pymonk_view_controller import \
    PymonkViewController
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class AnimToolsPanel(AMTool):
    """
    <p>
    <h3>Anim Tools Panel</h3>
    <br>
    <b><i>
    Supamonks Pymonk Anim Tools Interface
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
        return 'Anim Tools'

    def icon(self):
        """Tool Icon."""
        return "anim"

    def color(self):
        """Label Color."""
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        """Run Tool."""
        import warnings
        from supa.lib.py_tools.features.pymonk.models.pymonk_model import \
            PymonkModel
        from supa.lib.py_tools.features.pymonk.views.main_anim_tools_window import (
            MainAnimToolsWindow)
        from supa.lib.py_tools.qt.exceptions import UserCancelledWarning

        warnings.filterwarnings("ignore", category=UserCancelledWarning)
        self._model = PymonkModel()
        self._view = MainAnimToolsWindow()
        controller = PymonkViewController(model=self._model, view=self._view)
        controller.set_controller()
        controller.show_view(dockable=True)


AnimToolsPanel(get_toolbox_for(__file__))
