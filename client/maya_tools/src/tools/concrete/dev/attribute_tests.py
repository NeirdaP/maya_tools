"""Display Dialog tool module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class AddAttributeTest(AMTool):
    """
    <p>
    <h3>Add Attribute Test</h3>
    <br>
    <b><i>
    Run unit tests on smks_core.utils.maya.attributes module.
    </b></i>
    </p>
    """
    _icon_name = "query"

    def title(self):
        """Define title."""
        return 'Kbt Tests'

    def color(self):
        """Define color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run tool."""
        super().run()

        from smks_core.other_tests import run
        run()
