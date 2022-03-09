"""Display Dialog tool module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class KabaretToolsTest(AMTool):
    """
    <p>
    <h3>Kabaret Tools Tests</h3>
    <br>
    <b><i>
    Run unit tests on smks_core.pipe.kabaret_tools package to test current
    Kabaret Flow.
    </b></i>
    </p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(KabaretToolsTest, self).__init__(toolbox)

    def title(self):
        """Define title."""
        return 'Kbt Tests'

    def icon(self):
        """Define icon."""
        return "query"

    def color(self):
        """Define color."""
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        """Run tool."""

        super(KabaretToolsTest, self).run(session, environment, context_oid)
        from smks_core.test import test_kabaret_tools
        test_kabaret_tools.kabaret_tools_tests()


KabaretToolsTest(get_toolbox_for(__file__))
