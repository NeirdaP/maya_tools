from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class EyeModDialogTool(AMTool):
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
        super(EyeModDialogTool, self).__init__(toolbox)
        self._model = None
        self._view = None
        self._controller = None

    def title(self):
        return 'Create Eye'

    def icon(self):
        from maya_tools.supa.lib.py_tools.features.rig_eye.view.mod_view.eye_mod_dialog \
            import EyeMayaWidget
        return EyeMayaWidget.icon_name

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(EyeModDialogTool, self).run(session, environment, context_oid)
        from maya_tools.supa.lib.py_tools.features.rig_eye.model import RigEyeModel
        from maya_tools.supa.lib.py_tools.features.rig_eye.view.mod_view.eye_mod_dialog \
            import EyeMayaWidget
        from maya_tools.supa.lib.py_tools.features.rig_eye.controller.rig_eye_controller\
            import RigEyeController
        if not self._model:
            self._model = RigEyeModel()
        self._view = EyeMayaWidget()
        self._controller = RigEyeController(self._model, self._view)
        self._controller.set_controller()
        self._controller.show_view()


EyeModDialogTool(get_toolbox_for(__file__))
