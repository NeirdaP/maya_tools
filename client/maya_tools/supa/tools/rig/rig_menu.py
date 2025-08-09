from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class RigMenu(AMTool):
    """<p><h3>Rig Menu</h3></p><br>"""
    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "rig_menu"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        import supa.lib.py_tools.menus.rig
        # reload(rig)
        print("Done")


RigMenu(get_toolbox_for(__file__))
