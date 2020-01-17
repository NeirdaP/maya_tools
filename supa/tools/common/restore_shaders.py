"""restore_shaders module."""
import traceback
from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool

print '(module) {}'.format(__name__)


class RestoreShaders(AMTool):
    """
    <p><h3>Restore Shaders</h3></p>

    restore shaders from reference file for deformed selected items.
    """

    def __init__(self, toolbox):
        """Constructor."""
        super(RestoreShaders, self).__init__(toolbox)

    def title(self):
        """Tool Title."""
        return 'Restore Shaders'

    def icon(self):
        """Tool Icon."""
        return "restore_shaders"

    def color(self):
        """Label Color."""
        return 0, 255, 0

    def run(self, session, environment, context_oid):
        """Run Tool."""
        super(RestoreShaders, self).run(session, environment, context_oid)
        import maya.cmds
        maya.cmds.undoInfo(openChunk=True)
        try:
            from supa.tools.lib.py_tools.maya import shaders
            selected_transforms = maya.cmds.ls(
                sl=True, type='transform', long=True)
            shaders.restore_shaders(selected_transforms)
            print "Done"
        except Exception:
            traceback.print_exc()
        finally:
            maya.cmds.undoInfo(closeChunk=True)


RestoreShaders(get_toolbox_for(__file__))
