from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class SelectInMesh(AMTool):
    """
    <p><h3>
    Select any item that is connected into current selected item's inMesh
    attribute.
    </h3></p><br>
    """
    def __init__(self, toolbox):
        super(SelectInMesh, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "select_in_mesh"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(SelectInMesh, self).run(session, environment, context_oid)

        from smks_core.rigging import in_mesh_tools
        from smks_core.utils.maya import selection
        in_mesh_tools.select_in_msh(selection.get_selected_transforms())


SelectInMesh(get_toolbox_for(__file__))
