from supa.tools import Tool, get_toolbox_for


class Spell(Tool):

    def __init__(self, toolbox):
        super(Spell, self).__init__(toolbox)

    def title(self):
        return "SPL2"

    def icon(self):
        return "spell"

    def color(self):
        return self.get_color('blue')
        # return 120, 200, 255

    def run(self, session, environment, context_oid):
        # import imp
        from . import spl.spl_window.supaPoseLib_call as spl_call

        # imp.reload(spl_call)
        spl_call.spl_run()


Spell(get_toolbox_for(__file__))
