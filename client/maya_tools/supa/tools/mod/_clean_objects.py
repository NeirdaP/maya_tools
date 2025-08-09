from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMMELTool


class CleanObjects(AMMELTool):
    '''
    Clean selected object by exporting as an .obj file and re-importing it.
    '''

    def __init__(self, toolbox):
        super(CleanObjects, self).__init__(toolbox)

    def title(self):
        return "CleanObjects"

    def icon(self):
        return "clean"

    def color(self):
        return 60, 255, 255

    def get_mel_file(self):
        return "am/amCleanObject.mel"

    def run(self, session, environment, context_oid):
        import maya.mel as mel

        super(CleanObjects, self).run(session, environment, context_oid)
        mel.eval("amCleanObjectsUser(`ls -sl`);")


CleanObjects(get_toolbox_for(__file__))
