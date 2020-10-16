"""Actorize Tool."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class SkinningPanel(AMTool):
    """
    <p><h3>Skinning Panel</h3>
    <b><i>Show a skinning tools interface</i></b></p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(SkinningPanel, self).__init__(toolbox)
        self.model = None

    def title(self):
        """Define title."""
        return 'Skinning Pl'

    def icon(self):
        """Define icon."""
        return "skinning_panel"

    def color(self):
        """Define color."""
        return self.get_color('yellow')
        # return 240, 220, 0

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
