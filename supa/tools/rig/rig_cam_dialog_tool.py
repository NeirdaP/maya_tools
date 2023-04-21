from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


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
    def __init__(self, toolbox):
        super(RigCamDialogTool, self).__init__(toolbox)
        self._model = None
        self._view = None
        self._controller = None

    def title(self):
        return self.__class__.__name__

    def icon(self):
        from supa.lib.py_tools.features.rig_cam import Dialog
        return Dialog.icon_name

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(RigCamDialogTool, self).run(session, environment, context_oid)

        from supa.lib.py_tools.features.rig_cam import Model
        from supa.lib.py_tools.features.rig_cam import Dialog
        from supa.lib.py_tools.features.rig_cam import Controller

        if not self._model:
            self._model = Model()
        self._view = Dialog()
        self._controller = Controller(self._model, self._view)


RigCamDialogTool(get_toolbox_for(__file__))
