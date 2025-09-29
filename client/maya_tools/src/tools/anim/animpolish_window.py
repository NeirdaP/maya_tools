from maya_tools.src.services.constants import ToolColor
from maya_tools.src.tools import Tool, get_toolbox_for


class AnimPolishWindow(Tool):
    """
    <h3>AnimPolish Window</h3>
    <h5>DESCRIPTION</h5>
    <h6>Copy/Paste animation keys</h6>
    """
    def title(self):
        return "AnimPolish Window"

    def icon(self):
        return "animpolish_window"

    def color(self):
        return self.ToolColor.ORANGE

    def run(self, session, environment, context_oid):
        from maya_tools.src.third_party.animpolish_window import (
            AnimPolish_Window)
        AnimPolish_Window.Window()


AnimPolishWindow(get_toolbox_for(__file__))
