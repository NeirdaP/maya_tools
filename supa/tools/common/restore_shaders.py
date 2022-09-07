"""restore_shaders module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool
from smks_core.utils.maya import decorators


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
        return self.get_color('green')

    @decorators.undoable
    def restore_shaders(self):
        from smks_core.utils.maya import selection, shaders
        shaders.restore_shaders(selection.get_selected_transforms())
        print("Done")

    def run(self, session, environment, context_oid):
        """Run Tool."""
        super(RestoreShaders, self).run(session, environment, context_oid)
        self.restore_shaders()


RestoreShaders(get_toolbox_for(__file__))
