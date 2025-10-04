"""restore_shaders module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class ShadersDialogTool(AMTool):
    """
    <p>
    <h3>Shaders Dialog</h3>
    <br>
    <b><i>
    Restore shader assignations from an external reference file, on selected
    deformed items.
    </i></b>
    </p>
    """
    _icon_name = "shaders_dialog"

    def title(self):
        """Tool Title."""
        return 'Shaders Dialog'

    def color(self):
        """Label Color."""
        return self.ToolColor.GREEN

    def run(self):
        """Run Tool."""
        super().run()
        from smks_core.src.qt.dialogs import shaders_dialog
        self.dialog = shaders_dialog.ShadersWidget()
        self.dialog.show()
