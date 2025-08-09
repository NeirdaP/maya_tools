from maya_tools.supa.tools import Tool, get_toolbox_for

class AnimPolishWindow(Tool):
    """
    <h3>AnimPolish Window</h3>
    <h5>DESCRIPTION</h5>
    <h6>Copy/Paste animation keys</h6>
    """

    def __init__(self, toolbox):
        super(AnimPolishWindow, self).__init__(toolbox)

    def title(self):
        return "AnimPolish Window"

    def icon(self):
        return "animpolish_window"

    def color(self):
        return self.get_color('orange')
        # return 255, 200, 255

    def run(self, session, environment, context_oid):
        from maya_tools.supa.third_party.animpolish_window import AnimPolish_Window
        AnimPolish_Window.Window()



AnimPolishWindow(get_toolbox_for(__file__))
