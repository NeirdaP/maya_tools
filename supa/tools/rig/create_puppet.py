"""Create Puppet tool module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class CreatePuppet(AMTool):
    """
    <p>
    <h3>Create Puppet</h3>
    <br>
    <b><i>
    Create puppet geometries from a skinned item, made of mesh fragments
    defined by strongest skinning influences from each face
    </i></b>
    </p>
    """
    def __init__(self, toolbox):
        super(CreatePuppet, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return 'puppet'

    def color(self):
        return self.get_color('yellow')
        # return 240, 220, 0

    @property
    def selected_deformables(self):
        from smks_core.utils.maya import selection
        selected_deformables = selection.get_selected_deformables()
        if not selected_deformables:
            raise RuntimeError(
                'Please select at least one deformable item that is bound by '
                'a skinCluster.')
        return selected_deformables

    def run(self, session, environment, context_oid):
        super(CreatePuppet, self).run(session, environment, context_oid)
        from smks_core.maya.rigging import puppet_geo
        puppet_geo.create_puppets_from_skins(self.selected_deformables)


CreatePuppet(get_toolbox_for(__file__))
