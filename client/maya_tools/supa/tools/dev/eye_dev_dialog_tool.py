from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class EyeDevToolDialog(AMTool):
    """
    <p>
    <h3>Eye Rig Dialog</h3>
    <br>
    <b><i>
    Create a rigged Eye system.
    </b></i>
    </p>
    """
    def __init__(self, toolbox):
        super().__init__(toolbox)

    def title(self):
        return 'Eye Dev'

    def icon(self):
        return "eye_dialog"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        self.controller = EyeController()
        self.controller.create_dev_view()


EyeDevToolDialog(get_toolbox_for(__file__))
