from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class ShowLocalAxes(AMTool):
    """
    <p>
    <h3>Show Local Axes</h3>
    <br>
    <b><i>
    Set All Scene DisplayLocalRotation Axes 'On'
    </i></b>
    </p>
    """
    def __init__(self, toolbox):
        super(ShowLocalAxes, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "local_axes_on"

    def color(self):
        return self.get_color('green')
        # return 110, 220, 110

    def run(self, session, environment, context_oid):
        super(ShowLocalAxes, self).run(session, environment, context_oid)

        import maya.cmds as mc
        from smks_core.utils.maya import axes
        axes.show_items_local_axes(mc.ls(type='joint'))


ShowLocalAxes(get_toolbox_for(__file__))
