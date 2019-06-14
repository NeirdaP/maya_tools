from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool



class RigCam(AMTool):
    '''
        Rig a selected camera, or create a new one and rig it
    '''
    def __init__(self, toolbox):
        super(RigCam, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "rig_cam"

    def color(self):
        return 240, 220, 0

    def run(self, session, environment, context_oid):
        super(RigCam, self).run(session, environment, context_oid)
        from supa.tools.lib.py_tools.rigging import cam
        reload(cam)
        cam.rig_cams(current_selection=True)
        print "Done"


RigCam(get_toolbox_for(__file__))
