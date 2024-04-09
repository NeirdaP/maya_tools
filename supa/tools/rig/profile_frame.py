"""fix_skin Module."""

from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class ProfileFrame(AMTool):
    """
    <p>
    <h3>Profile Frame</h3>
    <br>
    <b><i>
    Profile current frame to perform an examination of scene rigs evaluation
    </i></b>
    </p>
    """

    def __init__(self, toolbox):
        """Constructor."""
        super(ProfileFrame, self).__init__(toolbox)
        self.model = None

    def title(self):
        """Tool Title."""
        return 'Profile Frame'

    def icon(self):
        """Tool Icon."""
        return 'profile'

    def color(self):
        """Label Color."""
        return self.get_color('yellow')
        # return 240, 220, 0

    def run(self, session, environment, context_oid):
        """Run Tool."""
        from smks_core.maya.rigging import profiler
        profiler.profile_frame()


ProfileFrame(get_toolbox_for(__file__))
