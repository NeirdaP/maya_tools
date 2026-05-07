"""restore_shaders module."""
from smks_core.src.maya.core.decorators import undoable
from maya_tools.src.tools.abstract.am_tool import AMTool


class RestoreShaders(AMTool):
    """
    <p>
    <h3>Restore Shaders</h3>
    <br>
    <b><i>
    Restore shader assignations from an external reference file, on selected
    deformed items.
    </i></b>
    </p>
    """
    _icon_name = "restore_shaders"

    def title(self):
        """Tool Title."""
        return 'Restore Shaders'

    def color(self):
        """Label Color."""
        return self.ToolColor.GREEN

    @undoable
    def restore_shaders(self):
        from smks_core.src.pymel.core.nodes.shader_utils import restore_shaders
        from smks_core.src.pymel.core.nodes.selection import get_selected_transforms
        restore_shaders(get_selected_transforms())
        print("Done")

    def run(self):
        """Run Tool."""
        super().run()
        self.restore_shaders()