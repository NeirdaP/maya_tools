"""uv_ui."""

from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


print 'uv_ui'


class Pymonk(AMTool):
    """<p><h3>Automonk Python</h3></p>"""

    def __init__(self, toolbox):
        """Constructor."""
        super(Pymonk, self).__init__(toolbox)
        self.model = None
        self.ui = None

    def title(self):
        """Tool Title."""
        return 'Uv Ui'

    def icon(self):
        """Tool Icon."""
        return "transfer_uv"

    def color(self):
        """Label Color."""
        return 110, 255, 110

    def run(self, session, environment, context_oid):
        """Run Tool."""
        # from supa.tools.lib.features.pymonk import model, controller
        # initialize_model = True
        # if not self.model or initialize_model:
        #     self.model = model.Model()
        # new_controller = controller.Controller(self.model)
        # new_controller.fire_view()

        from supa.tools.lib.py_tools.ui.blocs import uv_ui
        initialize_model = True
        if not self.model or initialize_model:
            self.model = uv_ui.UvUiModel()
        self.ui = uv_ui.UvUi(self.model)
        self.ui.show()


Pymonk(get_toolbox_for(__file__))
