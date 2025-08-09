from maya_tools.src.tools import get_toolbox_for
from maya_tools.src.tools.am_tool import AMTool


class AMMenu(AMTool):
    """
    <h3>AM_Menu</h3><br>
    """
    def title(self):
        return "AM Menu"

    def icon(self):
        return "am_menu"

    def color(self):
        return self.get_color('red')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from smks_core.tests import run
        run()
        print("Done")


AMMenu(get_toolbox_for(__file__))
