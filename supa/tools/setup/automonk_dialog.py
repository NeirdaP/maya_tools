"""Automonk Dialog tool module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMMELTool


class AutomonkDialog(AMMELTool):
    """
    <p><h3>Automonk(MEL) Dialog</p></h3>
    """

    def __init__(self, toolbox):
        super(AutomonkDialog, self).__init__(toolbox)

    def title(self):
        return "AutoMonk"

    def icon(self):
        return "automonk_dialog"

    def color(self):
        return self.get_color('blue')
        # return 0, 220, 255

    def get_mel_file(self):
        return "am/ui/Rigging/AutoMonk.mel"


AutomonkDialog(get_toolbox_for(__file__))
