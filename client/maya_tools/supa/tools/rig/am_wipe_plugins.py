from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class AMWipePlugins(AMTool):
    def title(self):
        return "AM Wipe"

    def icon(self):
        return "am_wipe"

    def color(self):
        return self.get_color('red')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from smks_core.src.maya.plugins import wipe_plugins
        wipe_plugins()


AMWipePlugins(get_toolbox_for(__file__))
