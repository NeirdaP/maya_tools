"""fix_skin Module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class FixSkinTool(AMTool):
    """
    <p><h3>Fix SkinClusters</h3></p>

    Forces Maya to Reevaluate all the scene's skinClusters.
    """
    _icon_name = "heal"

    def title(self):
        """Tool Title."""
        return 'Fix Skin'

    def color(self):
        """Label Color."""
        return self.ToolColor.GREEN

    def run(self):
        """Run Tool."""
        super().run()
        from smks_core.src.maya.core.nodes.dg.deformers.utils import force_eval
        force_eval()
        print("Done")
