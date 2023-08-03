"""Actorize Tool."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class ActorizeToolDialog(AMTool):
    """
    <p>
    <h3>Actorize</h3>
    <br>
    <b><i>
    Actorize Selected items by grouping them under a common group nammed
    "msh_grp" which will be parented to a set of 2 controllers.
    </i></b>
    </p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(ActorizeToolDialog, self).__init__(toolbox)
        self._dialog = None

    def title(self):
        """Define title."""
        return self.__class__.__name__

    def icon(self):
        """Define icon."""
        return "actor"

    def color(self):
        """Define color."""
        return self.get_color('green')

    def run(self, session, environment, context_oid):
        """Run tool."""
        super(ActorizeToolDialog, self).run(session, environment, context_oid)
        from supa.lib.py_tools.features.actorize.actorize_dialog import \
            ActorizeDialog
        self._dialog = ActorizeDialog()
        self._dialog.show()


ActorizeToolDialog(get_toolbox_for(__file__))
