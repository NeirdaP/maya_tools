"""Actorize Tool."""
import smks_core.tests.pipe.kabaret.burrow.kabaret_burrow_test
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class AttributesTool(AMTool):
    """
    <p><h3>Attributes Dialog</h3>
    <b><i>Show an attribute managment tools interface</i></b></p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super().__init__(toolbox)

    def title(self):
        """Define title."""
        return 'Attributes'

    def icon(self):
        """Define icon."""
        return "attributes_dialog"

    def color(self):
        """Define color."""
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        """Run tool."""
        super().run(session, environment, context_oid)
        from smks_core.api.attributes_tool.attributes_facade import (
            AttributesTools)

        smks_core.tests.pipe.kabaret.burrow.kabaret_burrow_test.run()


AttributesTool(get_toolbox_for(__file__))
