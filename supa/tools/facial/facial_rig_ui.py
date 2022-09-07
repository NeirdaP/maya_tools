"""Facial Ui Module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class FacialRigUi(AMTool):
    """<p><h3>Facial Tool Box</h3></p><br>"""

    def __init__(self, toolbox):
        """Constructor."""
        super(FacialRigUi, self).__init__(toolbox)
        self._model = None
        self._dialog = None

    @property
    def model(self):
        if not self._model:
            from supa.lib.py_tools.qt.dialogs import facial_dialog
            self._model = facial_dialog.FacialDialogModel()
        return self._model

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "facial_dialog"

    def color(self):
        return self.get_color('yellow')
        # return 255, 255, 0

    def run(self, session, environment, context_oid):
        super(FacialRigUi, self).run(session, environment, context_oid)
        from supa.lib.py_tools.qt.dialogs import facial_dialog
        print('Creating FacialRigUi() instance...')
        self._dialog = facial_dialog.FacialDialog(self.model)
        self._dialog.show()


FacialRigUi(get_toolbox_for(__file__))
