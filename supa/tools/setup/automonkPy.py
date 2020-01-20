"""fix_skin Module."""

from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


print 'automonkPy'


class AutomonkPy(AMTool):
    """<p><h3>Automonk Python</h3></p>"""

    def __init__(self, toolbox):
        """Constructor."""
        super(AutomonkPy, self).__init__(toolbox)
        self.model = None

    def title(self):
        """Tool Title."""
        return 'AutomonkPy'

    def icon(self):
        """Tool Icon."""
        return "automonk"

    def color(self):
        """Label Color."""
        return 220, 220, 0

    def run(self, session, environment, context_oid):
        """Run Tool."""
        from supa.tools.lib.features.automonk import model, controller
        initialize_model = True
        if not self.model or initialize_model:
            self.model = model.Model()
        new_controller = controller.Controller(self.model)
        new_controller.fire_view()


AutomonkPy(get_toolbox_for(__file__))
