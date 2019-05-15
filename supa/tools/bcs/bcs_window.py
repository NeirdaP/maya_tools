from supa.tools import Tool, get_toolbox


class BCSWindow(Tool):

    def title(self):
        return "BCS UI"

    def color(self):
        return 200, 255, 220

    def icon(self):
        return "bcs"

    def run(self, session, environment, context_oid):
        import maya.mel
        maya.mel.eval("DPK_bcsUI;")


BCSWindow(get_toolbox("BCS"))

