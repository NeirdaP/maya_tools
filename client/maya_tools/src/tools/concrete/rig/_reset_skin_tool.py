from maya_tools.src.tools.abstract.am_tool import AMTool


class ResetSkinTool(AMTool):
    """
    <p>
    <h3>Reset Skin</h3>
    <br>
    <b><i>
    Reset Selected item's skinCluster bind preMatrix if joints have been
    replaced after binding.
    </b></i>
    </p>
    """
    _icon_name = 'reset'

    def title(self):
        return self.__class__.__name__

    def color(self):
        return self.ToolColor.GREEN

    def run(self):
        super().run()
        from smks_core.src.maya.nodes.deformers.skin_clusters.utils import (
            reset_skin_cluster_from_selection)
        reset_skin_cluster_from_selection()
