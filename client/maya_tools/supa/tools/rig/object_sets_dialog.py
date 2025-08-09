"""Guides Dialog tool module."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class ObjectSetsDialog(AMTool):
    """
    <p><h3>Object Sets Dialog<br></h3>
    <b><i>Create and manage objectSets.</i></h3></p>
    """
    def title(self):
        return 'ObjectSets Dialog'

    def icon(self):
        return "attributes_dialog"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(ObjectSetsDialog, self).run(session, environment, context_oid)
        from smks_core.src.qt.dialogs import object_sets_dialog
        ui = object_sets_dialog.ObjectSetsWidget()
        ui.show()


ObjectSetsDialog(get_toolbox_for(__file__))
