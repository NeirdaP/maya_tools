from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class CleanItems(AMTool):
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
    def __init__(self, toolbox):
        super().__init__(toolbox)

    def title(self):
        return 'Clean Items'

    def icon(self):
        return "clean"

    def color(self):
        return self.get_color('blue')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from smks_core.src.maya.td.clean import clean_items
        from smks_core.src.maya.pymel_scene import get_selected_transforms
        from smks_core.src.qt.dialogs.info_dialog import InfoDialog

        message = clean_items(get_selected_transforms())
        info_dialog = InfoDialog(message)
        info_dialog.exec_()


CleanItems(get_toolbox_for(__file__))
