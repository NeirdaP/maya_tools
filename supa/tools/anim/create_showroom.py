"""fix_skin Module."""

from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool
import pymel.core as pm


class CreateShowroom(AMTool):
    """<p><h3>Reset Selected Items' Attributes</h3></p>"""

    def __init__(self, toolbox):
        """Constructor."""
        super(CreateShowroom, self).__init__(toolbox)
        self.model = None

    def title(self):
        """Tool Title."""
        return 'Create Showroom'

    def icon(self):
        """Tool Icon."""
        return "showroom"

    def color(self):
        """Label Color."""
        return self.get_color('yellow')
        # return 220, 220, 0

    def run(self, session, environment, context_oid):
        """Run Tool."""
        from smks_core.td import showroom
        selection = pm.ls(sl=True)
        showroom.create_showroom(
            camera='camera1', items=selection if selection else None)


CreateShowroom(get_toolbox_for(__file__))
