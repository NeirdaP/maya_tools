from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class LockNodes(AMTool):
    """
    <p><h3>
    Lock selected nodes.
    </h3></p><br>
    """
    def __init__(self, toolbox):
        super(LockNodes, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "lock"

    def color(self):
        return self.get_color('red')
        # return 220, 110, 110

    def run(self, session, environment, context_oid):
        super(LockNodes, self).run(session, environment, context_oid)

        from smks_core.maya import scene
        from smks_core.maya import selection
        scene.lock_nodes(selection.get_selected_items(), True)


LockNodes(get_toolbox_for(__file__))
