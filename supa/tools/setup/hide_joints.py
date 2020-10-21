"""Hide Joints tool module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class HideJoints(AMTool):
    """
    <p>
    <h3>Hide Joints</h3>
    <br>
    <b><i>
    Set All Scene Joints's draw Style to 'None'.
    </i></b>
    </p>
    """
    def __init__(self, toolbox):
        super(HideJoints, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "template_display"

    def color(self):
        return self.get_color('gray')
        # return 180, 110, 110

    def run(self, session, environment, context_oid):
        super(HideJoints, self).run(session, environment, context_oid)

        import maya.cmds as mc
        from smks_core.utils.maya import joints
        joints.set_draw_style(mc.ls(type='joint'), 2)


HideJoints(get_toolbox_for(__file__))
