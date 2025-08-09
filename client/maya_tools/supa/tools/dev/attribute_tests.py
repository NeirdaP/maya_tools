"""Display Dialog tool module."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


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

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(AddAttributeTest, self).__init__(toolbox)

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
        super(AddAttributeTest, self).run(session, environment, context_oid)

        from smks_core.other_tests.test_attributes import run
        run()


AddAttributeTest(get_toolbox_for(__file__))
