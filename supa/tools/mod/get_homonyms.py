from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class GetHomonyms(AMTool):
    """
    <p><h3>
    Clean selected items by exporting them into an .OBJ file and re-importing
    them one-by-one.
    </h3></p><br>
    """
    def __init__(self, toolbox):
        super(GetHomonyms, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "homonyms"

    def color(self):
        return 0, 220, 240

    def run(self, session, environment, context_oid):
        super(GetHomonyms, self).run(session, environment, context_oid)
        # from smks_core.utils.maya import clean, selection
        # from supa.tools.lib.py_tools.qt import dialogs

        # message = clean.clean_items(selection.get_selected_transforms())
        # info_dialog = dialogs.InfoDialog(message)
        # info_dialog.exec_()

        from smks_core.pipe import tools
        from supa.tools.lib.py_tools.qt import dialogs
        message = tools.sort_homonyms()
        info_dialog = dialogs.InfoDialog(message)
        info_dialog.exec_()


GetHomonyms(get_toolbox_for(__file__))
