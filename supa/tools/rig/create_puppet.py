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
        super().__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return 'puppet'

    def color(self):
        return self.get_color('yellow')
        # return 240, 220, 0

    @property
    def selected_deformables(self):
        from smks_core.src.maya.pymel_scene import \
            get_selected_deformables
        selected_deformables = get_selected_deformables()
        if not selected_deformables:
            raise RuntimeError('Please select at least one deformable item '
                               'that is bound by a skinCluster.')
        return selected_deformables

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from smks_core.src.maya.rigging.puppet_geo import create_puppets_from_skins
        create_puppets_from_skins(self.selected_deformables)


CreatePuppet(get_toolbox_for(__file__))
