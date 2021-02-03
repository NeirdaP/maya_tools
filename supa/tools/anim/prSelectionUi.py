from supa.tools import Tool, get_toolbox_for


class prSelectionUi(Tool):

    def __init__(self, toolbox):
        super(prSelectionUi, self).__init__(toolbox)

    def title(self):
        return "prSelectionUi"

    def icon(self):
        return "select"

    def color(self):
        return self.get_color('yellow')
        # return 255, 200, 255

    def run(self, session, environment, context_oid):
        # import imp
        from supa.third_party.samy import prSelectionUi
        prSelectionUi.UI()


prSelectionUi(get_toolbox_for(__file__))
