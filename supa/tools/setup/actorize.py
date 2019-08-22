"""Actorize Tool."""
from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool



class Actorize(AMTool):
    """
    Actorize Tool.

    <p><h3>Actorize Selected items by grouping them under a common group
    nammed "msh_grp" which will be parented to a set of 2 controllers.</h3>
    </p><br>.
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(Actorize, self).__init__(toolbox)

    def title(self):
        """Define title."""
        return self.__class__.__name__

    def icon(self):
        """Define icon."""
        return "actor"

    def color(self):
        """Define color."""
        return 100, 240, 0

    def run(self, session, environment, context_oid):
        """Run tool."""
        super(Actorize, self).run(session, environment, context_oid)
        from supa.tools.lib.features.actorize import actorize_ui
        reload(actorize_ui)
        actorize_ui.run()
        print "Done"


Actorize(get_toolbox_for(__file__))
