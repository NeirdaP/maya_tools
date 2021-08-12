from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class InOutMesh(AMTool):
    """
    <p>
    <h3>Connect outMesh into inMesh</h3>
    <br>
    <b><i>
    Connect first selected item's outMesh attribute into last selected item's
    inMesh attribute.
    <br>
    First.outMesh -> Last.inMesh
    </b></i>
    </p>
    """
    def __init__(self, toolbox):
        super(InOutMesh, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "in_mesh"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(InOutMesh, self).run(session, environment, context_oid)

        from smks_core.rigging import attributes
        from smks_core.utils.maya import selection
        source_msh, dest_msh = selection.get_selected_transforms()
        attributes.check_connectable_meshs(source_msh, dest_msh)
        attributes.connect_meshes(source_msh, dest_msh)


InOutMesh(get_toolbox_for(__file__))
