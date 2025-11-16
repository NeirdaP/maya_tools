"""Create Puppet tool module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class CreatePuppetTool(AMTool):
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
    _icon_name = 'puppet'

    def color(self):
        return self.ToolColor.YELLOW

    @property
    def selected_deformables(self):
        from smks_core.src.pymel.core.nodes.selection import get_selected_deformables
        selected_deformables = get_selected_deformables()
        if not selected_deformables:
            raise RuntimeError('Please select at least one deformable item '
                               'that is bound by a skinCluster.')
        return selected_deformables

    def run(self):
        super().run()
        from smks_core.src.pymel.core.nodes.puppet_geo import (
            create_puppets_from_skins)
        create_puppets_from_skins(self.selected_deformables)
