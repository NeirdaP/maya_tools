from maya_tools.src.tools.abstract.am_tool import AMTool
from maya_tools.src.lib.py_tools.features.rig_eye.view.rig_view import (
    EyeRigDialog)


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
    _icon_name = EyeRigDialog.icon_name
    _model = None
    _view = None
    _controller = None

    def title(self):
        return 'Eye Rig'

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super(EyeRigToolDialogTool, self).run()
        from maya_tools.src.lib.py_tools.features.rig_eye import Model
        from maya_tools.src.lib.py_tools.features.rig_eye import EyeRigDialog as View
        from maya_tools.src.lib.py_tools.features.rig_eye import Controller
        if not self._model:
            self._model = Model()
        self._view = View()
        self._controller = Controller(self._model, self._view)
