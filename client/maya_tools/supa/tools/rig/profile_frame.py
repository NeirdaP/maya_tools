"""fix_skin Module."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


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
    model = None

    def title(self):
        """Tool Title."""
        return 'Profile Frame'

    def icon(self):
        """Tool Icon."""
        return 'profile'

    def color(self):
        """Label Color."""
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        """Run Tool."""
        super().run(session, environment, context_oid)
        from smks_core.src.maya.rigging.profiler import profile_frame
        profile_frame()


ProfileFrame(get_toolbox_for(__file__))
