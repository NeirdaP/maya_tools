from supa.tools import get_toolbox_for
from .am.am_tool import AMMELTool


class AutomonkRig(AMMELTool):

    def __init__(self, toolbox):
        super(AutomonkRig, self).__init__(toolbox)

    def title(self):
        return "AM Rig"

    def icon(self):
        return "automonk"

    def get_mel_file(self):
        return "am/ui/Rigging/AutoMonk.mel"


AutomonkRig(get_toolbox_for(__file__))
