"""Clean Scene Module."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class CleanSceneDialog(AMTool):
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
    def __init__(self, toolbox):
        """Constructor."""
        super(CleanSceneDialog, self).__init__(toolbox)

    def title(self):
        """Title."""
        return 'Clean Scene'

    def icon(self):
        """Icon."""
        return "clean_dialog"

    def color(self):
        """Color."""
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        """Run."""
        super(CleanSceneDialog, self).run(session, environment, context_oid)
        from smks_core.src.qt.dialogs import scene_dialog
        new_ui = scene_dialog.SceneWidget()
        new_ui.show()
        print("Done")


CleanSceneDialog(get_toolbox_for(__file__))
