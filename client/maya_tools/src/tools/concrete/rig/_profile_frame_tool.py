"""fix_skin Module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class ProfileFrameTool(AMTool):
    """
    <p>
    <h3>Profile Frame</h3>
    <br>
    <b><i>
    Profile current frame to perform an examination of scene rigs evaluation
    </i></b>
    </p>
    """
    _icon_name = 'profile'
    model = None

    def title(self):
        """Tool Title."""
        return 'Profile Frame'

    def color(self):
        """Label Color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run Tool."""
        super().run()
        from smks_core.src.maya.rigging.profiler import profile_frame
        profile_frame()
