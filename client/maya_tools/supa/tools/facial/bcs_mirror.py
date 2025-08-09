from maya_tools.supa.tools import Tool, get_toolbox_for


class BCSMirror(Tool):

    def title(self):
        return "Mirror"

    def color(self):
        return 200, 255, 220

    def icon(self):
        return "bcs"

    def run(self, session, environment, context_oid):
        import maya.mel
        maya.mel.eval("DPK_mirrorGeoUI;")


BCSMirror(get_toolbox_for(__file__))
