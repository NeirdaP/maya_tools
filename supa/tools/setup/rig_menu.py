from supa.tools import get_toolbox_for
from .am.am_tool import AMTool


class RigMenu(AMTool):

    def __init__(self, toolbox):
        super(RigMenu, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "automonk"

    def run(self, session, environment, context_oid):
        super(RigMenu, self).run(session, environment, context_oid)
        from supa.tools.lib.menus import rig
        reload(rig)
        print "Done"


RigMenu(get_toolbox_for(__file__))
