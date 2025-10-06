"""Reset attributes Module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class ResetAttrsTool(AMTool):
    """<p><h3>Reset Selected Items' Attributes</h3></p>"""
    _icon_name = "reset_attributes"

    def title(self):
        """Tool Title."""
        return 'Reset Attrs'

    def color(self):
        """Label Color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run Tool."""
        super().run()

        from smks_core.api.reset_attributes.facades.facade import (
            ResetAttributesToolFacade)
        facade = ResetAttributesToolFacade()
        facade.run()
