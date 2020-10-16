"""Actorize Tool."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class RiggingPanel(AMTool):
    """
    <p><h3>Rigging Panel</h3>
    <b><i>Show a rigging tools interface</i></b></p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(RiggingPanel, self).__init__(toolbox)
        self.model = None

    def title(self):
        """Define title."""
        return 'Rigging Pl'

    def icon(self):
        """Define icon."""
        return "rigging_panel"

    def color(self):
        """Define color."""
        return self.get_color('yellow')
        # return 240, 220, 0

    def run(self, session, environment, context_oid):
        """Run tool."""
        super(RiggingPanel, self).run(session, environment, context_oid)
        from supa.lib.py_tools.features.rigging_panel import rp_model as model
        from supa.lib.py_tools.features.rigging_panel import rp_controller as ctrl

        if not self.model:
            self.model = model.Model()
        controller = ctrl.Controller(self.model)
        controller.show()


RiggingPanel(get_toolbox_for(__file__))
