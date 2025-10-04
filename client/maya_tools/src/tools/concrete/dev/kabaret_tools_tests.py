"""Display Dialog tool module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class KabaretToolsTest(AMTool):
    """
    <p>
    <h3>Kabaret Tools Tests</h3>
    <br>
    <b><i>
    Run unit tests on smks_core.pipe.kabaret package to tests current
    Kabaret Flow.
    </b></i>
    </p>
    """

    _icon_name = 'query'

    def title(self):
        """Define title."""
        return 'Kbt Tests'

    def color(self):
        """Define color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run tool."""

        super(KabaretToolsTest, self).run()
        from smks_core.tests import run
        run()
