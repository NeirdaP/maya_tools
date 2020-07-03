from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class ShowLocalAxes(AMTool):
    """<p><h3>Set All Scene Joints's draw Style to 'Bone'.</h3></p><br>"""
    def __init__(self, toolbox):
        super(ShowLocalAxes, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "local_axes_on"

    def color(self):
        return 220, 110, 110

    def run(self, session, environment, context_oid):
        super(ShowLocalAxes, self).run(session, environment, context_oid)

        import maya.cmds as mc
        from smks_core.utils.maya import axes
        axes.show_items_local_axes(mc.ls(type='joint'))


ShowLocalAxes(get_toolbox_for(__file__))
