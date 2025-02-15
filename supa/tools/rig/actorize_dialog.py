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
        super().__init__(toolbox)
        self._controller = None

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
        super().run(session, environment, context_oid)
        from supa.lib.py_tools.features.pymonk.model.pymonk_model import \
            PymonkModel
        from supa.lib.py_tools.features.actorize.actorize_dialog import (
            ActorizeDialog)
        from supa.lib.py_tools.features.pymonk.controller.\
            pymonk_view_controller import PymonkViewController
        model = PymonkModel()
        view = ActorizeDialog()
        self._controller = PymonkViewController(model, view)
        view.set_controller(self._controller)
        view.show()


ActorizeToolDialog(get_toolbox_for(__file__))
