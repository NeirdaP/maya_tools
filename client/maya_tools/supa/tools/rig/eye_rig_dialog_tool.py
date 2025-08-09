from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class EyeRigToolDialogTool(AMTool):
    """
    <p>
    <h3>Eye Rig Dialog</h3>
    <br>
    <b><i>
    Create a rigged Eye system.
    </b></i>
    </p>
    """
    _model = None
    _view = None
    _controller = None

    def title(self):
        return 'Eye Rig'

    def icon(self):
        from maya_tools.supa.lib.py_tools.features.rig_eye.view.rig_view import (
            EyeRigDialog)
        return EyeRigDialog.icon_name

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(EyeRigToolDialogTool, self).run(session, environment, context_oid)
        from maya_tools.supa.lib.py_tools.features.rig_eye import Model
        from maya_tools.supa.lib.py_tools.features.rig_eye import EyeRigDialog as View
        from maya_tools.supa.lib.py_tools.features.rig_eye import Controller
        if not self._model:
            self._model = Model()
        self._view = View()
        self._controller = Controller(self._model, self._view)


EyeRigToolDialogTool(get_toolbox_for(__file__))
