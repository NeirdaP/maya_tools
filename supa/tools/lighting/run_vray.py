from supa.tools import Tool, get_toolbox_for


class RunVray(Tool):
    """
    <h3>Load Vray</h3>
    """

    def __init__(self, toolbox):
        super(RunVray, self).__init__(toolbox)

    def title(self):
        return "Load VRay"

    def icon(self):
        return "vray"

    def color(self):
        return 214, 200, 158

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds
        import maya.mel as mel

        try:
            cmds.loadPlugin( 'vrayformaya.mll', quiet=True )
            cmds.setAttr ('defaultRenderGlobals.currentRenderer', "vray", type="string")
            mel.eval('vrayCreateVRaySettingsNode();')
        except Exception as e:
            print(e)


RunVray(get_toolbox_for(__file__))
