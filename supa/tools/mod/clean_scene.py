from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class CleanScene(AMTool):
    '''
        Rig a selected camera, or create a new one and rig it
    '''
    def __init__(self, toolbox):
        super(CleanScene, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "clean"

    def color(self):
        return 240, 220, 0

    def run(self, session, environment, context_oid):
        super(CleanScene, self).run(session, environment, context_oid)
        from supa.tools.lib.py_tools.ui import scene_ui
        reload(scene_ui)
        new_ui = scene_ui.SceneUi()
        new_ui.show()
        print "Done"


CleanScene(get_toolbox_for(__file__))
