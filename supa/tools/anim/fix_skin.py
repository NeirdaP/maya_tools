"""fix_skin Module."""
import smks_core.maya.deformers.tools
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class FixSkin(AMTool):
    """
    <p><h3>Fix SkinClusters</h3></p>

    Forces Maya to Reevaluate all the scene's skinClusters.
    """

    def __init__(self, toolbox):
        """Constructor."""
        super(FixSkin, self).__init__(toolbox)

    def title(self):
        """Tool Title."""
        return 'Fix Skin'

    def icon(self):
        """Tool Icon."""
        return "heal"

    def color(self):
        """Label Color."""
        return self.get_color('green')
        # return 55, 220, 55

    def run(self, session, environment, context_oid):
        """Run Tool."""
        super(FixSkin, self).run(session, environment, context_oid)
        from smks_core.maya import deformers
        smks_core.maya.deformers.tools.force_eval()
        print("Done")


FixSkin(get_toolbox_for(__file__))
