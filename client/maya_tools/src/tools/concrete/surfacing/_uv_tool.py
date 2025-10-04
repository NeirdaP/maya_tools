"""uv_tool."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class UvTool(AMTool):
    """<p><h3>Uv Tool</h3></p>"""
    _icon_name = "uv"

    _model = None
    _view = None
    _controller = None

    def title(self):
        """Tool Title."""
        return 'Uv Ui'

    def color(self):
        """Label Color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run Tool."""
        from maya_tools.src.lib.py_tools.features.uv_dialog.uv_dialog_model \
            import UvDialogModel
        from maya_tools.src.lib.py_tools.features.uv_dialog.uv_dialog \
            import UvDialog
        from maya_tools.src.lib.py_tools.features.uv_dialog.uv_controller \
            import UvController

        initialize_model = True
        if not self._model or initialize_model:
            self._model = UvDialogModel()

        self._view = UvDialog()

        self._controller = UvController(self._model, self._view)
        self._view.set_controller(self._controller)
        self._controller.show_view()
