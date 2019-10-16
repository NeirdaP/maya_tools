from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool  import AMTool


class AnimMenu(AMTool):
    '''<p><h3>Anim Menu</h3></p>'''
    def __init__(self, toolbox):
        super(AnimMenu, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "anim_menu"

    def color(self):
        return 220, 55, 55

    def run(self, session, environment, context_oid):
        super(AnimMenu, self).run(session, environment, context_oid)
        from supa.tools.lib.menus import anim
        # reload(anim)
        print "Done"


AnimMenu(get_toolbox_for(__file__))
