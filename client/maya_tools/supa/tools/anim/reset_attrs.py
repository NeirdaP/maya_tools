"""fix_skin Module."""

from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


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
        return self.get_color('yellow')
        # return 220, 220, 0

    def run(self, session, environment, context_oid):
        """Run Tool."""
        print('Attributes')
        from smks_core.src.qt.dialogs import reset_attributes_widget

        force_init_model = False

        if not self.model or force_init_model:
            print('creating new models')
            self.model = reset_attributes_dialog.ResetAttributesModel()
        my_ui = reset_attributes_dialog.ResetAttributesWidget(self.model)
        my_ui.show()
        # maya.cmds.headsUpMessage(
        #     'Selected {} animation curves.'.format(amount))


ResetAttrs(get_toolbox_for(__file__))
