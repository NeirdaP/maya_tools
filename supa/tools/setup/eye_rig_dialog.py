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
        self._model = None
        self._view = None
        self._controller = None

    def title(self):
        return 'Eye Rig'

    def icon(self):
        return "eye_dialog"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(EyeRigToolDialog, self).run(session, environment, context_oid)
        from smks_core.rigging.eye.eye_controller import Model
        from smks_core.rigging.eye.eye_controller import View
        from smks_core.rigging.eye.eye_controller import Controller
        if not self._model:
            self._model = Model()
        self._view = View()
        self._controller = Controller(self._model, self._view)
        # self._controller.create_rig_view()


EyeRigToolDialog(get_toolbox_for(__file__))
