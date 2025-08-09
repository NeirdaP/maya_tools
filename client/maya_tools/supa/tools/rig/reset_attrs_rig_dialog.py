"""Reset Attrs Rig Dialog Module."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class ResetAttrsRigDialogTool(AMTool):
    """
    <p><h3>Store default Values to Reset Selected Items' Attributes</h3></p>
    """
    model = None

    def title(self):
        """Tool Title."""
        return 'Reset Attrs'

    def icon(self):
        """Tool Icon."""
        return "reset_attributes"

    def color(self):
        """Label Color."""
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        """Run Tool."""
        print('Attributes')
        from smks_core.src.qt.dialogs.reset_attributes_widget import (
            ResetAttributesRigDialog)
        from smks_core.api.attributes_tool._attributes_controller import \
            AttributesController
        from smks_core.src.qt.dialogs.reset_attributes_widget import \
            ResetAttributesModel

        force_init_model = False

        if not self.model or force_init_model:
            print('creating new models')
            self.model = ResetAttributesModel()

        view = ResetAttributesRigDialog(self.model)

        controller = AttributesController(self.model, view)
        controller.show_view()

        # maya.cmds.headsUpMessage(
        #     'Selected {} animation curves.'.format(amount))


ResetAttrsRigDialogTool(get_toolbox_for(__file__))
