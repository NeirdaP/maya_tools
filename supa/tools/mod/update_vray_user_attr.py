from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class UpdateVRayUserAttr(AMTool):
    """
    <p><h3>
    Rig a selected camera, or create a new one<br>and rig it.
    </h3></p><br>
    """
    def __init__(self, toolbox):
        super(UpdateVRayUserAttr, self).__init__(toolbox)

    def title(self):
        return 'Vray_Attr'

    def icon(self):
        return "update"

    def color(self):
        return 220, 220, 0

    def run(self, session, environment, context_oid):
        super(UpdateVRayUserAttr, self).run(session, environment, context_oid)
        from smks_core.pipe import tools
        tools.update_vray_attr_from_asset()


UpdateVRayUserAttr(get_toolbox_for(__file__))
