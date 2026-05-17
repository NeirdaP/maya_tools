"""fix_skin Module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class SelectAnimCurvesTool(AMTool):
    """<p><h3>Select All Anim Curves</h3></p>"""
    _icon_name = "anim_curves"

    def title(self):
        """Tool Title."""
        return 'Sel Curves'

    def color(self):
        """Label Color."""
        return self.ToolColor.GREEN

    def run(self):
        """Run Tool."""
        super().run()
        from smks_core.src.maya.core.animation.utils import select_anim_curves

        from maya import cmds
        amount = select_anim_curves()
        cmds.headsUpMessage(f'Selected {amount} animation curves.')
