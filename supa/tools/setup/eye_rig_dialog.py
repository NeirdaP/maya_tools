from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class EyeRigToolDialog(AMTool):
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
        super(EyeRigToolDialog, self).__init__(toolbox)

    def title(self):
        return 'Eye Rig'

    def icon(self):
        return "eye_dialog"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(EyeRigToolDialog, self).run(session, environment, context_oid)
        # from supa.lib.py_tools.qt.dialogs.eye_rig_dialog import EyeRigDialog
        # self.dialog = EyeRigDialog()
        # self.dialog.show()
        from smks_core.rigging.eye import controller as eye_ctrl
        self.controller = eye_ctrl.EyeController()
        self.controller.create_rig_view()


EyeRigToolDialog(get_toolbox_for(__file__))
