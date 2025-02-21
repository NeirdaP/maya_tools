import smks_core.src.maya.plugins
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class AMWipePlugins(AMTool):

    def __init__(self, toolbox):
        super(AMWipePlugins, self).__init__(toolbox)

    def title(self):
        return "AM Wipe"

    def icon(self):
        return "am_wipe"

    def color(self):
        return self.get_color('red')

    def run(self, session, environment, context_oid):
        super(AMWipePlugins, self).run(session, environment, context_oid)
        # reload(scene)
        smks_core.src.maya.plugins.wipe_plugins()


AMWipePlugins(get_toolbox_for(__file__))
