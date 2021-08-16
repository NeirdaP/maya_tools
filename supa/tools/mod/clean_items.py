from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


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
        super(CleanItems, self).__init__(toolbox)

    def title(self):
        return 'Clean Items'

    def icon(self):
        return "clean"

    def color(self):
        return self.get_color('blue')

    def run(self, session, environment, context_oid):
        super(CleanItems, self).run(session, environment, context_oid)
        from smks_core.utils.maya import clean
        from smks_core.utils.maya import selection
        from supa.lib.py_tools.qt import smart_dialogs

        message = clean.clean_items(selection.get_selected_transforms())
        info_dialog = smart_dialogs.InfoDialog(message)
        info_dialog.exec_()


CleanItems(get_toolbox_for(__file__))
