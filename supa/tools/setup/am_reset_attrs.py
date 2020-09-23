from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMMELTool


class AMResetAttrs(AMMELTool):

    def __init__(self, toolbox):
        super(AMResetAttrs, self).__init__(toolbox)

    def title(self):
        return "AM Reset"

    def icon(self):
        return "am_reset"

    def color(self):
        # return 0, 220, 240
        return 128, 128, 128

    def get_mel_file(self):
        return "am/libraries/amAttr_lib.mel"

    def run(self, session, environment, context_oid):
        import maya.mel as mel

        super(AMResetAttrs, self).run(session, environment, context_oid)
        mel.eval("amResetObjectsAllAttrs(`ls -sl`);")


AMResetAttrs(get_toolbox_for(__file__))
