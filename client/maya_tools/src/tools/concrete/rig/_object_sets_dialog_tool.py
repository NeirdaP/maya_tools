"""Guides Dialog tool module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class ObjectSetsDialogTool(AMTool):
    """
    <p><h3>Object Sets Dialog<br></h3>
    <b><i>Create and manage objectSets.</i></h3></p>
    """
    _icon_name = "attributes_dialog"
    def title(self):
        return 'ObjectSets Dialog'

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        from smks_core.src.qt.dialogs import object_sets_dialog
        ui = object_sets_dialog.ObjectSetsWidget()
        ui.show()
