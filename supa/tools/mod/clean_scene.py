"""Clean Scene Module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class CleanScene(AMTool):
    """Clean Current Scene."""

    def __init__(self, toolbox):
        """Constructor."""
        super(CleanScene, self).__init__(toolbox)

    def title(self):
        """Title."""
        return self.__class__.__name__

    def icon(self):
        """Icon."""
        return "clean"

    def color(self):
        """Color."""
        return 240, 220, 0

    def run(self, session, environment, context_oid):
        """Run."""
        super(CleanScene, self).run(session, environment, context_oid)
        from supa.lib.py_tools.qt.dialogs import scene_dialog
        # reload(scene_dialog)
        new_ui = scene_dialog.SceneDialog()
        new_ui.show()
        print "Done"


CleanScene(get_toolbox_for(__file__))
