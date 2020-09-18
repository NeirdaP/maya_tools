"""fix_skin Module."""

from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class ProfileFrame(AMTool):
    """<p><h3>Automonk Python</h3></p>"""

    def __init__(self, toolbox):
        """Constructor."""
        super(ProfileFrame, self).__init__(toolbox)
        self.model = None

    def title(self):
        """Tool Title."""
        return 'Profile Frame'

    def icon(self):
        """Tool Icon."""
        return 'profiler'

    def color(self):
        """Label Color."""
        return 240, 220, 0

    def run(self, session, environment, context_oid):
        """Run Tool."""
        from smks_core.rigging import profiler
        profiler.profile_frame()


ProfileFrame(get_toolbox_for(__file__))
