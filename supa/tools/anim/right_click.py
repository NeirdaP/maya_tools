from supa.tools import Tool, get_toolbox_for


class RightClick(Tool):

    def __init__(self, toolbox):
        super(RightClick, self).__init__(toolbox)

    def title(self):
        return "RClick"

    def icon(self):
        return "right_click"

    def color(self):
        return self.get_color('pink')
        # return 255, 90, 220

    def run(self, session, environment, context_oid):
        # import imp
        from supa.tools.anim.utils import RC_menu

        # imp.reload(RC_menu)
        RC_menu.run()


RightClick(get_toolbox_for(__file__))
