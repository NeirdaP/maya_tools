"""Automonk Dialog tool module."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMMELTool


class AutomonkDialog(AMMELTool):
    """
    <p><h3>Automonk Dialog</h3>
    <br>
    <b><i>
    Open MEL script character Autorigging Interface
    </b></i>
    </p>
    """
    def title(self):
        return "AutoMonk"

    def icon(self):
        return "automonk_dialog"

    def color(self):
        return self.get_color('gray')

    def get_mel_file(self):
        return "am/ui/Rigging/AutoMonk.mel"


AutomonkDialog(get_toolbox_for(__file__))
