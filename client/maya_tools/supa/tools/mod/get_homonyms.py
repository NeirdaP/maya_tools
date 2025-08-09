
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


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
        super().__init__(toolbox)

    def title(self):
        return 'Homonyms'

    def icon(self):
        return "homonyms"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from smks_core.src.maya.nodes.naming.homonyms import sort_homonyms
        from smks_core.src.qt.dialogs.info_dialog import InfoDialog
        message = sort_homonyms()
        info_dialog = InfoDialog(message)
        info_dialog.exec_()


GetHomonyms(get_toolbox_for(__file__))
