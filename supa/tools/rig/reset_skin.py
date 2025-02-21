from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class ResetSkin(AMTool):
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
    def __init__(self, toolbox):
        super().__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return 'reset'

    def color(self):
        return self.get_color('green')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from smks_core.src.maya.nodes.deformers.skin_clusters.tools import (
            reset_skin_cluster_from_selection)
        reset_skin_cluster_from_selection()


ResetSkin(get_toolbox_for(__file__))
