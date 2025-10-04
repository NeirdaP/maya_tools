"""Actorize Tool."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class AttributesTool(AMTool):
    """
    <p><h3>Attributes Dialog</h3>
    <b><i>Show an attribute management concrete interface</i></b></p>
    """
    _icon_name = "attributes_dialog"

    def title(self):
        """Define title."""
        return 'Attributes'

    def color(self):
        """Define color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run tool."""
        super().run()
        from smks_core.api.attributes_tool.attributes_facade import (
            AttributesToolFacade)
        facade = AttributesToolFacade()
        facade.run()
