from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class ShowJoints(AMTool):
    """<p><h3>Set All Scene Joints's draw Style to 'Bone'.</h3></p><br>"""
    def __init__(self, toolbox):
        super(ShowJoints, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "normal_display"

    def color(self):
        return 220, 110, 110

    def run(self, session, environment, context_oid):
        super(ShowJoints, self).run(session, environment, context_oid)

        import maya.cmds as mc
        from smks_core.utils.maya import joints
        joints.set_draw_style(mc.ls(type='joint'), 0)


ShowJoints(get_toolbox_for(__file__))
