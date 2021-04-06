from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class EyeModDialog(AMTool):
    """
    <p>
    <h3>Eye Mod Dialog</h3>
    <br>
    <b><i>
    Create a settable Eye msh group with a placement locator.
    </b></i>
    </p>
    """
    def __init__(self, toolbox):
        super(EyeModDialog, self).__init__(toolbox)

    def title(self):
        return 'Create Eye'

    def icon(self):
        return "eye_dialog"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(EyeModDialog, self).run(session, environment, context_oid)
        from smks_core.rigging.eye.controllers import controller
        self.controller = controller.EyeController()
        self.controller.create_mod_view()


EyeModDialog(get_toolbox_for(__file__))
