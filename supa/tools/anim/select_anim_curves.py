"""fix_skin Module."""
from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool  import AMTool


class SelectAnimCurves(AMTool):
    """<p><h3>Select All Anim Curves</h3></p>"""

    def __init__(self, toolbox):
        """Constructor."""
        super(SelectAnimCurves, self).__init__(toolbox)

    def title(self):
        """Tool Title."""
        return 'Select Anim Curves'

    def icon(self):
        """Tool Icon."""
        return "anim_curves"

    def color(self):
        """Label Color."""
        return 55, 220, 55

    def run(self, session, environment, context_oid):
        """Run Tool."""
        super(SelectAnimCurves, self).run(session, environment, context_oid)
        from supa.tools.lib.py_tools.maya import animation
        import maya.cmds
        amount = animation.select_anim_curves()
        maya.cmds.headsUpMessage(
            'Selected {} animation curves.'.format(amount))

SelectAnimCurves(get_toolbox_for(__file__))
