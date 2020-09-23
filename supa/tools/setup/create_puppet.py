from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class CreatePuppet(AMTool):
    """
    <p><h3>
    Create puppet geometries based on stronger influence from a skinned item.
    </h3></p><br>
    """
    def __init__(self, toolbox):
        super(CreatePuppet, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return 'puppet'

    def color(self):
        return 240, 220, 0

    def run(self, session, environment, context_oid):
        super(CreatePuppet, self).run(session, environment, context_oid)
        from smks_core.rigging import puppet_geo
        from smks_core.utils.maya import selection
        selected_deformables = selection.get_selected_deformables()
        if not selected_deformables:
            raise RuntimeError(
                'Please select at least one deformatble item that is bound by '
                'a skinCluster.')

        puppet_geo.create_puppet_from_skin(selected_deformables[0])


CreatePuppet(get_toolbox_for(__file__))
