"""Actorize Tool."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class RiggingDialog(AMTool):
    """
    <p><h3>Rigging Panel</h3>
    <b><i>Show a rigging tools interface</i></b></p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(RiggingDialog, self).__init__(toolbox)
        self._model = None
        self.view = None
        self.controller = None

    def title(self):
        """Define title."""
        return 'Rigging'

    def icon(self):
        """Define icon."""
        return "rigging_dialog"

    def color(self):
        """Define color."""
        return self.get_color('yellow')
        # return 240, 220, 0

    @property
    def model(self):
        reset_model = True
        if not self._model or reset_model:
            from supa.lib.py_tools.features.rigging_dialog import Model
            self._model = Model()
        return self._model

    def run(self, session, environment, context_oid):
        """Run tool."""
        super(RiggingDialog, self).run(session, environment, context_oid)

        from supa.lib.py_tools.features.rigging_dialog import View
        from supa.lib.py_tools.features.rigging_dialog import Controller
        self.view = View()
        self.controller = Controller(self.model, self.view)


RiggingDialog(get_toolbox_for(__file__))
