"""Actorize Tool."""
from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class RiggingPanel(AMTool):
    """
    Actorize Tool.

    <p><h3>Actorize Selected items by grouping them under a common group
    nammed "msh_grp" which will be parented to a set of 2 controllers.</h3>
    </p><br>.
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(RiggingPanel, self).__init__(toolbox)

    def title(self):
        """Define title."""
        return self.__class__.__name__

    def icon(self):
        """Define icon."""
        return "rig"

    def color(self):
        """Define color."""
        return 150, 150, 0

    def run(self, session, environment, context_oid):
        """Run tool."""
        super(RiggingPanel, self).run(session, environment, context_oid)
        from supa.tools.lib.features.rigging_panel import rp_model as model
        from supa.tools.lib.features.rigging_panel import rp_controller as ctrl

        force_init_model = False
        if force_init_model or 'MODEL' not in locals():
            MODEL = model.Model()
        print MODEL
        print super(type(MODEL), MODEL)
        controller = ctrl.Controller(MODEL)
        controller.show()


RiggingPanel(get_toolbox_for(__file__))
