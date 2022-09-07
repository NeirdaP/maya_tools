from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class RigCam(AMTool):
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
        super(RigCam, self).__init__(toolbox)
        self.ui = None

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "rig_cam"

    def color(self):
        return self.get_color('yellow')
        # return 240, 220, 0

    def run(self, session, environment, context_oid):
        super(RigCam, self).run(session, environment, context_oid)
        from supa.lib.py_tools.features.rig_cam import rig_cam_dialog
        # reload(rig_cam_dialog)
        print('launching rig_cam...')
        self.ui = rig_cam_dialog.RigCamDialog()
        self.ui.show()
        # print "Done"


RigCam(get_toolbox_for(__file__))
