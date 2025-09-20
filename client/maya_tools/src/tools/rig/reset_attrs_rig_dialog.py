"""Reset Attrs Rig Dialog Module."""
from maya_tools.src.tools import get_toolbox_for
from maya_tools.src.tools.am_tool import AMTool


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
        from smks_core.api.reset_attributes._controller import (
            ResetAttributesController)
        from smks_core.src.qt.dialogs.reset_attributes_widget import (
            ResetAttributesRigDialog)
        from smks_core.api.reset_attributes._model import ResetAttributesModel

        model = ResetAttributesModel()
        view = ResetAttributesRigDialog(model)
        controller = ResetAttributesController(model, view)
        controller.show_view()


ResetAttrsRigDialogTool(get_toolbox_for(__file__))
