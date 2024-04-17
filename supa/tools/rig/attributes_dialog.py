"""Actorize Tool."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class AttributesDialog(AMTool):
    """
    <p><h3>Attributes Dialog</h3>
    <b><i>Show an attribute managment tools interface</i></b></p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super().__init__(toolbox)
        self._model = None

    def title(self):
        """Define title."""
        return 'Attributes'

    def icon(self):
        """Define icon."""
        return "attributes_dialog"

    def color(self):
        """Define color."""
        return self.get_color('yellow')

    @property
    def model(self):
        if not self._model:
            from supa.lib.py_tools.qt.extendable_model import ExtendableModel
            self._model = ExtendableModel()
        return self._model

    def run(self, session, environment, context_oid):
        """Run tool."""
        super().run(session, environment, context_oid)

        from supa.lib.py_tools.qt.dialogs.attributes_dialog import (
            AttributesDialog)
        from supa.lib.py_tools.features.attributes.attributes_controller import \
            AttributesController
        view = AttributesDialog(self.model)
        controller = AttributesController(self.model, view)
        view.show()


AttributesDialog(get_toolbox_for(__file__))
