from typing import Tuple

from maya_tools.src.tools.abstract.tool import Tool


class MessageTool(Tool):

    def __init__(self):
        super().__init__()
        self.message = ''
        self.tool_title = 'Message'
        self.tool_icon = ''

    def title(self):
        return self.tool_title

    def tooltip(self):
        return "<h3>%s</h3>" % self.tool_title

    @property
    def icon_name(self) -> str:
        return 'tool'

    # def icon(self):
    #     return self.tool_icon if self.tool_icon else super().icon()

    def color(self) -> Tuple[int, int, int]:
        return self.ToolColor.YELLOW

    def run(self):
        import maya.cmds as cmds
        cmds.confirmDialog(
            title='Information', message=self.message, button=['Ok'],
            cancelButton='Ok', dismissString='Ok')
