from maya_tools.src.tools.abstract.am_tool import AMTool
from smks_core.src.qt.decorators import show_error_dialog


class CleanItemsTool(AMTool):
    """
    <p>
    <h3>Clean Items</h3>
    <br>
    <b><i>
    Clean selected items by exporting them into an .OBJ file and re-importing
    them back, replacing their old version placed in amBackup group.
    </b></i>
    </p>
    """
    def title(self):
        return 'Clean Items'

    @property
    def icon_name(self):
        return "clean"

    def color(self):
        return self.ToolColor.BLUE

    @show_error_dialog
    def run(self):
        super().run()
        from smks_core.src.pymel.core.nodes.selection import (
            get_selected_transforms)
        from smks_core.src.pymel.core.utils import clean_items

        # from smks_core.src.qt.dialogs.info_dialog import InfoDialog
        # message = clean_items(get_selected_transforms())
        # info_dialog = InfoDialog(message)
        # info_dialog.exec_()

        clean_items(get_selected_transforms())
