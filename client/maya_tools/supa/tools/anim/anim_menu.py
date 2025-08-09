from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class AnimMenu(AMTool):
    '''<p><h3>Anim Menu</h3></p>'''
    def __init__(self, toolbox):
        super(AnimMenu, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "anim_menu"

    def color(self):
        return self.get_color('red')
        # return 220, 55, 55

    def run(self, session, environment, context_oid):
        super(AnimMenu, self).run(session, environment, context_oid)
        from maya_tools.supa.lib.py_tools.menus import anim
        print("Done")


AnimMenu(get_toolbox_for(__file__))
