from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class RigMenu(AMTool):
    '''
        <p><h3>Rig Menu</h3></p><br>
    '''
    def __init__(self, toolbox):
        super(RigMenu, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "rig_menu"

    def color(self):
        return 240, 220, 0

    def run(self, session, environment, context_oid):
        super(RigMenu, self).run(session, environment, context_oid)
        from supa.tools.lib.menus import rig
        reload(rig)
        print "Done"


RigMenu(get_toolbox_for(__file__))
