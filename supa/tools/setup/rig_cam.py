from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class RigCam(AMTool):
    """
    <p><h3>
    Rig a selected camera, or create a new one<br>and rig it.
    </h3></p><br>
    """
    def __init__(self, toolbox):
        super(RigCam, self).__init__(toolbox)
        self.ui = None

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "rig_cam"

    def color(self):
        return 240, 220, 0

    def run(self, session, environment, context_oid):
        super(RigCam, self).run(session, environment, context_oid)
        from supa.tools.lib.features.rig_cam import rig_cam_ui
        reload(rig_cam_ui)
        print 'launching rig_cam...'
        self.ui = rig_cam_ui.RigCamUi()
        self.ui.show()
        # print "Done"


RigCam(get_toolbox_for(__file__))
