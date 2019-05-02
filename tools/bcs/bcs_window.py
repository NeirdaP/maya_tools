from tools import Tool, get_toolbox


class BCSWindow(Tool):

    def run(self):
        import maya.mel
        maya.mel.eval("DPK_bcsUI;")

    def title(self):
        return "BCS UI"

    def color(self):
        return 200, 255, 220

    def icon(self):
        return "bcs"


BCSWindow(get_toolbox("BCS"))

