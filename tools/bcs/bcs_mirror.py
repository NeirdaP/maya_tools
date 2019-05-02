from tools import Tool, get_toolbox


class BCSMirror(Tool):

    def run(self):
        import maya.mel
        maya.mel.eval("DPK_mirrorGeoUI;")

    def title(self):
        return "Mirror"

    def color(self):
        return 200, 255, 220

    def icon(self):
        return "bcs"


BCSMirror(get_toolbox("BCS"))
