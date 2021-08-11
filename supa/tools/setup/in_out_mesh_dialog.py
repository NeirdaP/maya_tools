from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class InOutMeshDialog(AMTool):
    """
    <p><h3>
    Lock selected nodes.
    </h3></p><br>
    """
    def __init__(self, toolbox):
        super(InOutMeshDialog, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "dialog"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(InOutMeshDialog, self).run(session, environment, context_oid)

        from smks_core.rigging import attributes
        from smks_core.utils.maya import selection
        source_msh, dest_msh = selection.get_selected_transforms()
        attributes.check_connectable_meshs(source_msh, dest_msh)
        attributes.connect_meshes(source_msh, dest_msh)


InOutMeshDialog(get_toolbox_for(__file__))
