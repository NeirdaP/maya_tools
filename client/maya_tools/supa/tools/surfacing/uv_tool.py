"""uv_tool."""

from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool

print('importing uv_tool...')


class UvTool(AMTool):
    """<p><h3>Uv Tool</h3></p>"""

    def __init__(self, toolbox):
        """Constructor."""
        super(UvTool, self).__init__(toolbox)
        self._model = None
        self._view = None
        self._controller = None
        print('initializing UvTool...')

    def title(self):
        """Tool Title."""
        return 'Uv Ui'

    def icon(self):
        """Tool Icon."""
        return "uv"

    def color(self):
        """Label Color."""
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        """Run Tool."""
        from maya_tools.supa.lib.py_tools.features.uv_dialog.uv_dialog_model \
            import UvDialogModel
        from maya_tools.supa.lib.py_tools.features.uv_dialog.uv_dialog \
            import UvDialog
        from maya_tools.supa.lib.py_tools.features.uv_dialog.uv_controller \
            import UvController

        initialize_model = True
        if not self._model or initialize_model:
            self._model = UvDialogModel()

        self._view = UvDialog()

        self._controller = UvController(self._model, self._view)
        self._view.set_controller(self._controller)
        self._controller.show_view()


UvTool(get_toolbox_for(__file__))
