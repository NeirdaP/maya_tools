"""fix_skin Module."""

from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class Pymonk(AMTool):
    """
    <p>
    <h3>Pymonk</h3>
    <br>
    <b><i>
    Supamonks Python Autorig (Not fully implemented yet)
    </i></b>
    </p>
    """

    def __init__(self, toolbox):
        """Constructor."""
        super(Pymonk, self).__init__(toolbox)
        self.model = None

    def title(self):
        """Tool Title."""
        return 'Pymonk'

    def icon(self):
        """Tool Icon."""
        return "pymonk_yellow"

    def color(self):
        """Label Color."""
        # return 240, 220, 0
        return 128, 128, 128

    def run(self, session, environment, context_oid):
        """Run Tool."""
        from supa.lib.py_tools.features.pymonk import model, controller
        initialize_model = True
        if not self.model or initialize_model:
            self.model = model.Model()
        new_controller = controller.Controller(self.model)
        new_controller.fire_view()


Pymonk(get_toolbox_for(__file__))
