"""fix_skin Module."""
from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool  import AMTool


class ResetAttrs(AMTool):
    """<p><h3>Reset Attributes</h3></p>"""

    def __init__(self, toolbox):
        """Constructor."""
        super(ResetAttrs, self).__init__(toolbox)

    def title(self):
        """Tool Title."""
        return 'Reset Attrs'

    def icon(self):
        """Tool Icon."""
        return "reset"

    def color(self):
        """Label Color."""
        return 220, 220, 0

    def run(self, session, environment, context_oid):
        """Run Tool."""
        print 'Attributes'
        from supa.tools.lib.py_tools.ui import reset_attributes_ui

        MODEL = reset_attributes_ui.ResetAttributesModel()
        my_ui = reset_attributes_ui.ResetAttributesUi(MODEL)
        my_ui.show()
        # maya.cmds.headsUpMessage(
        #     'Selected {} animation curves.'.format(amount))

ResetAttrs(get_toolbox_for(__file__))
