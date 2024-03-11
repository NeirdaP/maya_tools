"""Skinning Dialog tool module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class SkinningDialog(AMTool):
    """
    <p><h3>Skinning Dialog</h3>
    <b><i>Show a skinning tools interface</i></b></p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super().__init__(toolbox)
        self._model = None
        self._view = None

    def title(self):
        """Define title."""
        return 'Skinning'

    def icon(self):
        """Define icon."""
        return "skinning_dialog"

    def color(self):
        """Define color."""
        return self.get_color('yellow')

    @property
    def model(self):
        self._model = None
        if not self._model:
            from supa.lib.py_tools.features.skinning_panel import skin_model
            self._model = skin_model.Model()
        return self._model

    @property
    def view(self):
        from supa.lib.py_tools.features.skinning_panel.skinning_panel_dialog \
            import SkinningPanelDialog
        self._view = None
        if not self._view:
            self._view = SkinningPanelDialog()
        return self._view

    def run(self, session, environment, context_oid):
        """Run tool."""
        super().run(session, environment, context_oid)
        from supa.lib.py_tools.features.skinning_panel.\
            skinning_panel_controller import SkinningPanelController

        controller = SkinningPanelController(self.model)
        controller.view = self.view
        controller.show()



SkinningDialog(get_toolbox_for(__file__))
