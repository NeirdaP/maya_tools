"""Clean Scene Module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class CleanSceneDialogTool(AMTool):
    """
    <p>
    <h3>Clean Scene Dialog</h3>
    <br>
    <b><i>
    Open the Clean Scene Dialog to delete ghost shapes, empty reference nodes
    or remove unused nodes and plug-ins.
    </b></i>
    </p>
    """

    def title(self):
        """Title."""
        return 'Clean Scene'

    @property
    def icon_name(self):
        """Icon."""
        return "clean_dialog"

    def color(self):
        """Color."""
        return self.ToolColor.YELLOW

    def run(self):
        """Run."""
        super().run()
        from smks_core.src.qt.dialogs import scene_dialog
        new_ui = scene_dialog.SceneWidget()
        new_ui.show()
        print("Done")
