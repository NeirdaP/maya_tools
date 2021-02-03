"""fix_skin Module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class SelectAnimCurves(AMTool):
    """<p><h3>Select All Anim Curves</h3></p>"""

    def __init__(self, toolbox):
        """Constructor."""
        super(SelectAnimCurves, self).__init__(toolbox)

    def title(self):
        """Tool Title."""
        return 'Sel Curves'

    def icon(self):
        """Tool Icon."""
        return "anim_curves"

    def color(self):
        """Label Color."""
        return self.get_color('green')
        # return 55, 255, 55

    def run(self, session, environment, context_oid):
        """Run Tool."""
        super(SelectAnimCurves, self).run(session, environment, context_oid)
        from smks_core.utils.maya import animation
        import maya.cmds
        amount = animation.select_anim_curves()
        maya.cmds.headsUpMessage(
            'Selected {} animation curves.'.format(amount))


SelectAnimCurves(get_toolbox_for(__file__))
