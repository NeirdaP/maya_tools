from maya_tools.src.tools.abstract.am_tool import AMTool
from smks_core.src.qt.decorators import show_error_dialog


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

    @show_error_dialog
    def run(self):
        super().run()
        from smks_core.src.pymel.core.nodes.dg.skin_clusters import (
            reset_skin_cluster_from_selection)
        reset_skin_cluster_from_selection()
