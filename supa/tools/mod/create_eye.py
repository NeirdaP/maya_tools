from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class CreateEye(AMTool):
    """
    <p>
    <h3>Create Eye</h3>
    <br>
    <b><i>
    Create a settable Eye msh group with a placement locator.
    </b></i>
    </p>
    """
    def __init__(self, toolbox):
        super(CreateEye, self).__init__(toolbox)

    def title(self):
        return 'Create Eye'

    def icon(self):
        return "eye_dialog"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(CreateEye, self).run(session, environment, context_oid)

        from supa.lib.py_tools.qt.dialogs.eye_mod_dialog import EyeModDialog
        self.dialog = EyeModDialog()
        self.dialog.show()


CreateEye(get_toolbox_for(__file__))
