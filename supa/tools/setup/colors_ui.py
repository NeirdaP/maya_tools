from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class ColorsUi(AMTool):
    """
    <p><h3>
    Rig a selected camera, or create a new one<br>and rig it.
    </h3></p><br>
    """
    def __init__(self, toolbox):
        super(ColorsUi, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "colors"

    def color(self):
        return 0, 255, 0

    def run(self, session, environment, context_oid):
        super(ColorsUi, self).run(session, environment, context_oid)
        from smks_core.rigging import display as rig_display
        import maya.cmds as mc
        rig_display.set_auto_color(mc.ls(sl=True))


ColorsUi(get_toolbox_for(__file__))
