"""restore_shaders module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class ShadersDialog(AMTool):
    """
    <p>
    <h3>Shaders Dialog</h3>
    <br>
    <b><i>
    Restore shader assignations from an external reference file, on selected
    deformed items.
    </i></b>
    </p>
    """

    def __init__(self, toolbox):
        """Constructor."""
        super(ShadersDialog, self).__init__(toolbox)

    def title(self):
        """Tool Title."""
        return 'Shaders Dialog'

    def icon(self):
        """Tool Icon."""
        return "shaders_dialog"

    def color(self):
        """Label Color."""
        return self.get_color('green')

    def run(self, session, environment, context_oid):
        """Run Tool."""
        super(ShadersDialog, self).run(session, environment, context_oid)
        from supa.lib.py_tools.qt.dialogs import shaders_dialog
        self.dialog = shaders_dialog.ShadersDialog()
        self.dialog.show()


ShadersDialog(get_toolbox_for(__file__))
