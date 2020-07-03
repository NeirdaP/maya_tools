from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class HideLocalAxes(AMTool):
    """<p><h3>Set All Scene Joints's draw Style to 'Bone'.</h3></p><br>"""
    def __init__(self, toolbox):
        super(HideLocalAxes, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "local_axes_off"

    def color(self):
        return 220, 110, 110

    def run(self, session, environment, context_oid):
        super(HideLocalAxes, self).run(session, environment, context_oid)

        import maya.cmds as mc
        from smks_core.utils.maya import axes
        axes.hide_items_local_axes(mc.ls(type='joint'))


HideLocalAxes(get_toolbox_for(__file__))
