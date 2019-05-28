from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMMELTool


class AutomonkRig(AMMELTool):

    def __init__(self, toolbox):
        super(AutomonkRig, self).__init__(toolbox)

    def title(self):
        return "AM Rig"

    def icon(self):
        return "am_rig"

    def get_mel_file(self):
        return "am/ui/Rigging/AutoMonk.mel"


AutomonkRig(get_toolbox_for(__file__))
