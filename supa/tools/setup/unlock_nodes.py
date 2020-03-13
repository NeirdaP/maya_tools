from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class UnlockNodes(AMTool):
    """
    <p><h3>
    Reveal interesting history for the entire scene.
    </h3></p><br>
    """
    def __init__(self, toolbox):
        super(UnlockNodes, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "lock"

    def color(self):
        return 220, 220, 0

    def run(self, session, environment, context_oid):
        super(UnlockNodes, self).run(session, environment, context_oid)

        from supa.tools.lib.py_tools.maya import scene, selection
        scene.lock_nodes(selection.get_selected_items())


UnlockNodes(get_toolbox_for(__file__))
