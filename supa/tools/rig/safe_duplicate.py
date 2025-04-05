"""Actorize Tool."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class SafeDuplicate(AMTool):
    """
    <p><h3>Safe Duplicate<br></h3>
    <b><i>Create a safe duplicate for each selected transform.</i></b></p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(SafeDuplicate, self).__init__(toolbox)
        self.model = None

    def title(self):
        """Define title."""
        return "S Duplicate"

    def icon(self):
        """Define icon."""
        return "safe_duplicate"

    def color(self):
        """Define color."""
        return self.get_color('yellow')
        # return 240, 220, 0

    def run(self, session, environment, context_oid):
        """Run tool."""
        super(SafeDuplicate, self).run(session, environment, context_oid)
        from smks_core.src.maya.pymel_scene import \
            get_selected_deformables
        from smks_core.src.maya.rigging.safe_duplicate import safe_duplicates
        safe_duplicates(get_selected_deformables())


SafeDuplicate(get_toolbox_for(__file__))
