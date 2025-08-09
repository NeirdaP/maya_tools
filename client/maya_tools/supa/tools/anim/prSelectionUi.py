from maya_tools.supa.tools import Tool, get_toolbox_for


class prSelectionUi(Tool):

    def __init__(self, toolbox):
        super().__init__(toolbox)

    def title(self):
        return "prSelectionUi"

    def icon(self):
        return "select"

    def color(self):
        return self.get_color('yellow')
        # return 255, 200, 255

    def run(self, session, environment, context_oid):
        from maya_tools.supa.third_party import prSelectionUi
        prSelectionUi.UI()


prSelectionUi(get_toolbox_for(__file__))
