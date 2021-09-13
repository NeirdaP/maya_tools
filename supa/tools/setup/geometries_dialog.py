from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class GeometriesDialog(AMTool):
    """
    <p>
    <h3>Geometries Dialog</h3>
    <br>
    <b><i>
    Toolbox to deal with inMesh outMesh connections more easily.
    </b></i>
    </p>
    """
    def __init__(self, toolbox):
        super(GeometriesDialog, self).__init__(toolbox)

    def title(self):
        return 'Geometries'

    def icon(self):
        return "geometries_dialog"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(GeometriesDialog, self).run(session, environment, context_oid)
        from supa.lib.py_tools.qt.dialogs import geometries_dialog
        self.dialog = geometries_dialog.GeometriesDialog()
        self.dialog.show()


GeometriesDialog(get_toolbox_for(__file__))
