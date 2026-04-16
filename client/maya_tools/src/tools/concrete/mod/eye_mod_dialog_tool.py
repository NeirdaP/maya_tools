from maya_tools.src.tools.abstract.am_tool import AMTool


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
    _model = None
    _view = None
    _controller = None

    def title(self):
        return 'Create Eye'

    @property
    def icon_name(self):
        from maya_tools.src.lib.py_tools.features.rig_eye.\
            view.mod_view.eye_mod_dialog import EyeMayaWidget
        return EyeMayaWidget.icon_name

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        from maya_tools.src.lib.py_tools.features.rig_eye.model import (
            RigEyeModel)
        from maya_tools.src.lib.py_tools.features.rig_eye.view.mod_view.\
            eye_mod_dialog import EyeMayaWidget
        from maya_tools.src.lib.py_tools.features.rig_eye.controller.\
            rig_eye_controller import RigEyeController
        if not self._model:
            self._model = RigEyeModel()
        self._view = EyeMayaWidget()
        logger = None  # TODO - Define
        self._controller = RigEyeController(self._model, self._view, logger)
        self._controller.set_controller()
        self._controller.show_view()
