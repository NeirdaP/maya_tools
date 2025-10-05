from maya_tools.src.tools.abstract.tool import Tool


class BCSWindowTool(Tool):
    _icon_name = "bcs"

    def title(self):
        return "BCS UI"

    def color(self):
        return 200, 255, 220

    def run(self):
        import maya.mel
        maya.mel.eval("DPK_bcsUI;")
