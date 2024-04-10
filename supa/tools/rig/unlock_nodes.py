from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class UnlockNodes(AMTool):
    """
    <p><h3>
    Unlock selected nodes.
    </h3></p><br>
    """
    def __init__(self, toolbox):
        super(UnlockNodes, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "unlock"

    def color(self):
        return self.get_color('green')
        # return 110, 220, 110

    def run(self, session, environment, context_oid):
        super(UnlockNodes, self).run(session, environment, context_oid)

        from smks_core.maya import scene
        from smks_core.maya import selection
        scene.lock_nodes(selection.get_selected_items(), False)


UnlockNodes(get_toolbox_for(__file__))
