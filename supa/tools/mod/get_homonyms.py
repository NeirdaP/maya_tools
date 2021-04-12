from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class GetHomonyms(AMTool):
    """
    <p>
    <h3>Get Homonyms</h3>
    <br>
    <b><i>
    Query a list of items with the same short name in the scene.
    </b></i>
    </p>
    """
    def __init__(self, toolbox):
        super(GetHomonyms, self).__init__(toolbox)

    def title(self):
        return 'Homonyms'

    def icon(self):
        return "homonyms"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(GetHomonyms, self).run(session, environment, context_oid)
        # from smks_core.utils.maya import clean, selection
        # from supa.lib.py_tools.qt.dialogs._abstract_dialogs import MayaDockableDialog

        # message = clean.clean_items(selection.get_selected_transforms())
        # info_dialog = dialogs.InfoDialog(message)
        # info_dialog.exec_()

        from smks_core.pipe import tools
        from supa.lib.py_tools.qt.dialogs._abstract_dialogs import MayaDockableDialog
        message = tools.sort_homonyms()
        info_dialog = smart_dialogs.InfoDialog(message)
        info_dialog.exec_()


GetHomonyms(get_toolbox_for(__file__))
