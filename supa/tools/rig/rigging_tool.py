"""Actorize Tool."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class RiggingTool(AMTool):
    """
    <p><h3>Rigging Panel</h3>
    <b><i>Show a rigging tools interface</i></b></p>
    """
    facade = None

    def title(self):
        """Define title."""
        return 'Rigging'

    def icon(self):
        """Define icon."""
        return "rigging_dialog"

    def color(self):
        """Define color."""
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        """Run tool."""
        super().run(session, environment, context_oid)
        from supa.lib.py_tools.features.rigging_dialog.rigging_tool import (
            RiggingToolFacade)
        self.facade = RiggingToolFacade()
        self.facade.run()


RiggingTool(get_toolbox_for(__file__))
