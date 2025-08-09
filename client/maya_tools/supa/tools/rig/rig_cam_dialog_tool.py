from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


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
    _model = None
    _view = None
    _controller = None

    def title(self):
        return self.__class__.__name__

    def icon(self):
        from maya_tools.supa.lib.py_tools.features.rig_cam import Dialog
        return Dialog.icon_name

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)

        from maya_tools.supa.lib.py_tools.features.rig_cam import Model
        from maya_tools.supa.lib.py_tools.features.rig_cam import Dialog
        from maya_tools.supa.lib.py_tools.features.rig_cam import Controller

        if not self._model:
            self._model = Model()
        self._view = Dialog()
        self._controller = Controller(self._model, self._view)


RigCamDialogTool(get_toolbox_for(__file__))
