from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class ResetSkin(AMTool):
    """<p><h3>Select destination items and a source item last.</h3></p><br>"""
    def __init__(self, toolbox):
        super(ResetSkin, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "reset"

    def color(self):
        return 100, 240, 100

    def run(self, session, environment, context_oid):
        super(ResetSkin, self).run(session, environment, context_oid)
        from supa.tools.lib.third_party.edgard_cross_scripts import reset_skin
        reset_skin.reset_skin()


ResetSkin(get_toolbox_for(__file__))
