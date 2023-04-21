from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class RigMenu(AMTool):
    """<p><h3>Rig Menu</h3></p><br>"""
    def __init__(self, toolbox):
        super(RigMenu, self).__init__(toolbox)
        # self.set_color('yellow')

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "rig_menu"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(RigMenu, self).run(session, environment, context_oid)
        import supa.lib.py_tools.menus.rig
        # reload(rig)
        print("Done")


RigMenu(get_toolbox_for(__file__))
