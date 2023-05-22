from supa.tools import Tool, get_toolbox_for


class AnimUI(Tool):

    def __init__(self, toolbox):
        super(AnimUI, self).__init__(toolbox)

    def title(self):
        return "AnimUI"

    def icon(self):
        return "anim_ui"

    def color(self):
        return self.get_color('orange')
        # return 255, 200, 255

    def run(self, session, environment, context_oid):
        # import imp
        from .animUI.animUI_window import animUI_call

        # imp.reload(animUI_call)
        animUI_call.run()


AnimUI(get_toolbox_for(__file__))
