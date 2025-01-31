"""Reset Attrs Rig Dialog Module."""
from supa.lib.py_tools.features.attributes.attributes_controller import \
    AttributesController
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class ResetAttrsRigDialogTool(AMTool):
    """
    <p><h3>Store default Values to Reset Selected Items' Attributes</h3></p>
    """

    def __init__(self, toolbox):
        """Constructor."""
        super().__init__(toolbox)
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

    def run(self, session, environment, context_oid):
        """Run Tool."""
        print('Attributes')
        from supa.lib.py_tools.qt.dialogs import reset_attributes_dialog
        from supa.lib.py_tools.qt.dialogs.reset_attributes_dialog import (
            ResetAttributesRigDialog)

        force_init_model = False

        if not self.model or force_init_model:
            print('creating new models')
            self.model = reset_attributes_dialog.ResetAttributesModel()


        view = ResetAttributesRigDialog(self.model)

        controller = AttributesController(self.model, view)
        controller.show_view()

        # maya.cmds.headsUpMessage(
        #     'Selected {} animation curves.'.format(amount))


ResetAttrsRigDialogTool(get_toolbox_for(__file__))
