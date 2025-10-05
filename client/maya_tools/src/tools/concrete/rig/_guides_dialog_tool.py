"""Guides Dialog tool module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class GuideDialogTool(AMTool):
    """
    <p><h3>Guides<br></h3>
    <b><i>Select destination items and a source item last.</i></h3></p>
    """
    _icon_name = "guides_dialog"
    def title(self):
        return 'Guides'

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        from smks_core.src.qt.dialogs import guides_dialog
        ui = guides_dialog.GuidesWidget()
        ui.show()
