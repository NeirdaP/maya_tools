"""Actorize Tool."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class RiggingTool(AMTool):
    """
    <p><h3>Rigging Panel</h3>
    <b><i>Show a rigging tools interface</i></b></p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super().__init__(toolbox)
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

    @property
    def model(self):
        reset_model = True
        if not self._model or reset_model:
            from supa.lib.py_tools.features.rigging_dialog.model.rigging_dialog_model import RiggingDialogModel
            self._model = RiggingDialogModel()
        return self._model

    def run(self, session, environment, context_oid):
        """Run tool."""
        super().run(session, environment, context_oid)

        from supa.lib.py_tools.features.rigging_dialog.controller.\
            rigging_dialog_controller import RiggingDialogController
        from supa.lib.py_tools.features.rigging_dialog.view.rigging_dialog\
            import RiggingDialog
        self.view = RiggingDialog()
        self.controller = RiggingDialogController(self.model, self.view)


RiggingTool(get_toolbox_for(__file__))
