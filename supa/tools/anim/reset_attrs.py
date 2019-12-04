"""fix_skin Module."""

from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool  import AMTool

class ResetAttrs(AMTool):
    """<p><h3>Reset Selected Items' Attributes</h3></p>"""

    def __init__(self, toolbox):
        """Constructor."""
        super(ResetAttrs, self).__init__(toolbox)
        self.model = None

    def title(self):
        """Tool Title."""
        return 'Reset Attrs'

    def icon(self):
        """Tool Icon."""
        return "reset_attributes"

    def color(self):
        """Label Color."""
        return 220, 220, 0

    def run(self, session, environment, context_oid):
        """Run Tool."""
        print 'Attributes'
        import os
        from supa.tools.lib.py_tools.ui import reset_attributes_ui

        force_init_model = False

        if not self.model or force_init_model:
            print 'creating new model'
            self.model = reset_attributes_ui.ResetAttributesModel()
        my_ui = reset_attributes_ui.ResetAttributesUi(self.model)
        my_ui.show()
        # maya.cmds.headsUpMessage(
        #     'Selected {} animation curves.'.format(amount))

ResetAttrs(get_toolbox_for(__file__))
