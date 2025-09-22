"""Reset Attrs Rig Dialog Module."""
from maya_tools.src.tools import get_toolbox_for
from maya_tools.src.tools.am_tool import AMTool


class ResetAttrsRigDialogTool(AMTool):
    """
    <p><h3>Store default Values to Reset Selected Items' Attributes</h3></p>
    """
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
        super().run(session, environment, context_oid)
        from smks_core.api.reset_attributes.facades.rig_facade import (
            ResetAttributesRigToolFacade)
        facade = ResetAttributesRigToolFacade()
        facade.run()


ResetAttrsRigDialogTool(get_toolbox_for(__file__))
