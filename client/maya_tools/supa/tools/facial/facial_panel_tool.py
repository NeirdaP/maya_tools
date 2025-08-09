"""Facial Ui Module."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class FacialPanelTool(AMTool):
    """<p><h3>Facial Panel Tool</h3></p><br>"""

    def __init__(self, toolbox):
        """Constructor."""
        super().__init__(toolbox)
        self._model = None
        self._controller = None
        self._view = None

    @property
    def model(self):
        if not self._model:
            from maya_tools.supa.lib.py_tools.features.facial_panel.facial_panel_model \
                import FacialPanelModel
            self._model = FacialPanelModel()
        return self._model

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "facial_dialog"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        print('Creating FacialPanelDialog() instance...')
        from maya_tools.supa.lib.py_tools.features.facial_panel.facial_panel_controller \
            import FacialPanelController
        from maya_tools.supa.lib.py_tools.features.facial_panel.facial_panel_dialog \
            import FacialPanelDialog
        print(FacialPanelDialog)
        model = self.model
        self._view = FacialPanelDialog()
        self._controller = FacialPanelController(model, self._view)
        self._view.show()


FacialPanelTool(get_toolbox_for(__file__))
