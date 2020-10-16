from supa.tools import Tool, get_toolbox_for


class FacialUI(Tool):

    def __init__(self, toolbox):
        super(FacialUI, self).__init__(toolbox)

    def title(self):
        return "Facial"

    def icon(self):
        return "facial"

    def color(self):
        return self.get_color('yellow')
        # return 255, 90, 220

    def run(self, session, environment, context_oid):
        # import imp
        from supa.tools.anim.facial_tools import facialUI_win

        # imp.reload(facialUI_win)
        facialUI_win.run()


FacialUI(get_toolbox_for(__file__))
