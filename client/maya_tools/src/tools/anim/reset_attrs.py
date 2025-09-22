"""Reset attributes Module."""
from maya_tools.src.tools import get_toolbox_for
from maya_tools.src.tools.am_tool import AMTool


class ResetAttrs(AMTool):
    """<p><h3>Reset Selected Items' Attributes</h3></p>"""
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

        from smks_core.api.reset_attributes.facades.facade import (
            ResetAttributesToolFacade)
        facade = ResetAttributesToolFacade()
        facade.run()


ResetAttrs(get_toolbox_for(__file__))
