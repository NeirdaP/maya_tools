from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMMELTool


class AMClean(AMMELTool):

    def __init__(self, toolbox):
        super(AMClean, self).__init__(toolbox)

    def title(self):
        return "AM Clean"

    def icon(self):
        return "am_clean"

    def get_mel_file(self):
        return "am/amCleanObject.mel"


AMClean(get_toolbox_for(__file__))
