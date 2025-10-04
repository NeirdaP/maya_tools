from maya_tools.src.tools.abstract.am_tool import AMTool
from maya_tools.src.lib.py_tools.features.rig_cam import Dialog


class RigCamDialogTool(AMTool):
    """
    <p>
    <h3>Rig Cam</h3>
    <br>
    <b><i>
    Rig either selected camera or a new one.
    </i></b>
    </p>
    """
    _icon_name = Dialog.icon_name
    _model = None
    _view = None
    _controller = None

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()

        from maya_tools.src.lib.py_tools.features.rig_cam import Model
        from maya_tools.src.lib.py_tools.features.rig_cam import Controller

        if not self._model:
            self._model = Model()
        self._view = Dialog()
        self._controller = Controller(self._model, self._view)
