"""Automonk Dialog tool module."""
from maya_tools.src.tools.abstract.am_tool import AMMELTool


class AutomonkDialogTool(AMMELTool):
    """
    <p><h3>Automonk Dialog</h3>
    <br>
    <b><i>
    Open MEL script character Autorigging Interface
    </b></i>
    </p>
    """
    _icon_name = "automonk_dialog"
    def title(self):
        return "AutoMonk"

    def color(self):
        return self.ToolColor.GREY

    def get_mel_file(self):
        return "am/ui/Rigging/AutoMonk.mel"