from supa.tools import get_toolbox_for
from .am.am_tool import AMTool


class SmksMenus(AMTool):

    def __init__(self, toolbox):
        super(SmksMenus, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "automonk"

    def run(self, session, environment, context_oid):
        super(SmksMenus, self).run(session, environment, context_oid)
        from supa.tools.lib.py_tools import menu
        print "Done"


SmksMenus(get_toolbox_for(__file__))
