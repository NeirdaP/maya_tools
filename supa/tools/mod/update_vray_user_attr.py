from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class UpdateVRayUserAttr(AMTool):
    """
    <p>
    <h3>Update VRay User Attribute</h3>
    <br>
    <b><i>
    Update or Add VrayUserAttr string attribute on every member of the
    {scene based asset_name}_BKSN with value:
    <br>
    'ASSETNAME={asset_name}'; 'TYPENAME={asset_type}'; '{asset_name}=sel;'
    </b></i>
    </p>
    """
    def __init__(self, toolbox):
        super(UpdateVRayUserAttr, self).__init__(toolbox)

    def title(self):
        return 'Vray_Attr'

    def icon(self):
        return "update"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(UpdateVRayUserAttr, self).run(session, environment, context_oid)
        from smks_core.pipe import tools
        tools.update_vray_attr_from_asset()


UpdateVRayUserAttr(get_toolbox_for(__file__))
