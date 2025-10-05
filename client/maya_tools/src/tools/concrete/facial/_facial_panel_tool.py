"""Facial Ui Module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class FacialPanelTool(AMTool):
    """<p><h3>Facial Panel Tool</h3></p><br>"""
    _icon_name = "facial_dialog"

    _model = None
    _controller = None
    _view = None

    @property
    def model(self):
        if not self._model:
            from maya_tools.src.lib.py_tools.features.facial_panel.facial_panel_model \
                import FacialPanelModel
            self._model = FacialPanelModel()
        return self._model

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        print('Creating FacialPanelDialog() instance...')
        from maya_tools.src.lib.py_tools.features.facial_panel.facial_panel_controller \
            import FacialPanelController
        from maya_tools.src.lib.py_tools.features.facial_panel.facial_panel_dialog \
            import FacialPanelDialog
        print(FacialPanelDialog)
        model = self.model
        self._view = FacialPanelDialog()
        self._controller = FacialPanelController(model, self._view)
        self._view.show()
