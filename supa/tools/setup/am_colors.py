from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMMELTool


class AMColors(AMMELTool):

    def __init__(self, toolbox):
        super(AMColors, self).__init__(toolbox)

    def title(self):
        return "AM Colors"

    def icon(self):
        return "am_color"

    def color(self):
        return self.get_color('green')

    def get_mel_file(self):
        return "am/libraries/amDisplay_lib.mel"


AMColors(get_toolbox_for(__file__))
