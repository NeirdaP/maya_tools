from maya_tools.src.tools.abstract.tool import Tool


class SpreadTheLoveTool(Tool):
    """
    <h3>A Few Love In This Sad World</h3>
    """

    _icon_name = 'love'

    def title(self):
        return "Love"

    def color(self):
        return 255, 90, 220

    def run(self):
        from maya_tools.src.tools.concrete.common.stl import stl_mainDialog_call
        stl_mainDialog_call.run()
