"""Actorize Tool."""
from supa.tools import get_toolbox_for
from supa.lib.mel_tools.am.am_tool import AMTool


class SkinningPanel(AMTool):
    """
    Actorize Tool.

    <p><h3>Actorize Selected items by grouping them under a common group
    nammed "msh_grp" which will be parented to a set of 2 controllers.</h3>
    </p><br>.
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(SkinningPanel, self).__init__(toolbox)
        self.model = None

    def title(self):
        """Define title."""
        return self.__class__.__name__

    def icon(self):
        """Define icon."""
        return "skinning_panel"

    def color(self):
        """Define color."""
        return 240, 220, 0

    def run(self, session, environment, context_oid):
        """Run tool."""
        super(SkinningPanel, self).run(session, environment, context_oid)
        from supa.lib.py_tools.features.skinning_panel import skin_model as model
        from supa.lib.py_tools.features.skinning_panel import skin_controller

        if not self.model:
            self.model = model.Model()
        controller = skin_controller.Controller(self.model)
        controller.show()


SkinningPanel(get_toolbox_for(__file__))
