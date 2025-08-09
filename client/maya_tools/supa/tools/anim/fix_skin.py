"""fix_skin Module."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class FixSkin(AMTool):
    """
    <p><h3>Fix SkinClusters</h3></p>

    Forces Maya to Reevaluate all the scene's skinClusters.
    """

    def __init__(self, toolbox):
        """Constructor."""
        super().__init__(toolbox)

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
        super().run(session, environment, context_oid)
        from smks_core.src.maya.nodes.deformers.tools import force_eval
        force_eval()
        print("Done")


FixSkin(get_toolbox_for(__file__))
