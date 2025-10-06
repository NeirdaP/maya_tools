from maya_tools.src.tools.abstract.tool import Tool


class AnimPolishDialogTool(Tool):
    """
    <h3>AnimPolish Window</h3>
    <h5>DESCRIPTION</h5>
    <h6>Copy/Paste animation keys</h6>
    """
    _icon_name = "animpolish_window"

    def title(self):
        return "AnimPolish Window"

    def color(self):
        return self.ToolColor.ORANGE

    def run(self):
        from maya_tools.src.third_party.animpolish_window import (
            AnimPolish_Window)
        AnimPolish_Window.Window()
