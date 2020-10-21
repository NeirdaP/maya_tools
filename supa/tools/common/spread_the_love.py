from supa.tools import Tool, get_toolbox_for


class SpreadTheLove(Tool):
    """
    <h3>A Few Love In This Sad World</h3>
    """

    def __init__(self, toolbox):
        super(SpreadTheLove, self).__init__(toolbox)

    def title(self):
        return "Love"

    def icon(self):
        return "love"

    def color(self):
        return 255, 90, 220

    def run(self, session, environment, context_oid):
        # import imp
        from supa.tools.common.stl import stl_mainDialog_call

        # imp.reload(stl_mainDialog_call)
        stl_mainDialog_call.run()


SpreadTheLove(get_toolbox_for(__file__))
