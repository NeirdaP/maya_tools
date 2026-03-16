"""Display Dialog tool module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class DevDialog(AMTool):
    """
    <p>
    <h3>Dev Dialog</h3>
    <br>
    <b><i>
    Open a toolbox to help with python module management:
    <br>
    - List address of different Supamonks packages
    <br>
    </b></i>
    </p>
    """
    _icon_name = "dev_dialog"
    _model = None
    ui = None

    def title(self):
        """Define title."""
        return 'Dev'

    def color(self):
        """Define color."""
        return self.ToolColor.GREEN

    # @property
    # def models(self):
    #     if not self._model:
    #         from maya_tools.src.lib.py_tools.qt.dialogs import display_dialog
    #         self._model = display_dialog.DisplayDialogModel()
    #     return self._model

    def run(self):
        """Run tool."""
        super().run()
        from maya_tools.src.lib.py_tools.features.dev_dialog import DevMayaWidget

        self.ui = DevMayaWidget()
        self.ui.show()
