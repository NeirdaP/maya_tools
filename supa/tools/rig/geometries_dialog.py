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
        super().__init__(toolbox)
        self.dialog = None

    def title(self):
        return 'Geometries'

    def icon(self):
        return "geometries_dialog"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from supa.lib.py_tools.qt.dialogs.geometries_dialog import (
            GeometriesDialog)
        from smks_core.shared_controllers.maya_rigging_controller import (
            MayaRiggingController)
        self.dialog = GeometriesDialog()
        controller = MayaRiggingController()
        self.dialog.set_controller(controller)
        self.dialog.show()


GeometriesDialog(get_toolbox_for(__file__))
