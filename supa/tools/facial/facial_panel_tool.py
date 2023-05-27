"""Facial Ui Module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class FacialPanelTool(AMTool):
    """<p><h3>Facial Panel Tool</h3></p><br>"""

    def __init__(self, toolbox):
        """Constructor."""
        super(FacialPanelTool, self).__init__(toolbox)
        self._model = None
        self._controller = None
        self._view = None

    @property
    def model(self):
        if not self._model:
            from supa.lib.py_tools.features.facial_panel.facial_panel_model \
                import FacialPanelModel
            from supa.lib.py_tools.qt.dialogs import facial_dialog
            self._model = FacialPanelModel()
        return self._model

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "facial_dialog"

    def color(self):
        return self.get_color('yellow')
        # return 255, 255, 0

    def run(self, session, environment, context_oid):
        super(FacialPanelTool, self).run(session, environment, context_oid)
        print('Creating FacialPanelDialog() instance...')
        from supa.lib.py_tools.features.facial_panel.facial_panel_controller \
            import FacialPanelController
        from supa.lib.py_tools.features.facial_panel.facial_panel_dialog \
            import FacialPanelDialog
        print(FacialPanelDialog)
        self._view = FacialPanelDialog(self.model)
        self._controller = FacialPanelController(self.model, self._view)
        self._controller.show_view()


FacialPanelTool(get_toolbox_for(__file__))
