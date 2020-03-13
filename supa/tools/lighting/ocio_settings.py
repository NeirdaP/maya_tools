from supa.tools import Tool, get_toolbox_for


class OCIOSettings(Tool):
    """
    <h3>OCIO Converter</h3>
    Create a VRay Color converter an switch all selected nodes with these new conversion nodes
    """

    def __init__(self, toolbox):
        super(OCIOSettings, self).__init__(toolbox)

    def title(self):
        return "OCIO Conversion"

    def icon(self):
        return "colorspace_settings"

    def color(self):
        return 200, 200, 200

    @classmethod
    def set_ocio_config(cls):
        import maya.cmds as cmds
        from . import ocio_dialog

        dialog = ocio_dialog.OCIOConfigPicker()
        result = dialog.exec_()

        if not result or result == dialog.Rejected:
            return

        settings = dialog.get_settings()
        config_file = settings.get("config_file")
        render_color_space = settings.get("rendering_space")
        input_color_space = settings.get("input_space")
        view_color_space = settings.get("view_space")

        cmds.colorManagementPrefs(e=True, configFilePath=config_file)
        cmds.colorManagementPrefs(e=True, cmEnabled=True)
        cmds.colorManagementPrefs(e=True, cmConfigFileEnabled=True)
        cmds.colorManagementPrefs(e=True, ocioRulesEnabled=True)

        cmds.colorManagementPrefs(e=True, viewTransformName=view_color_space)
        cmds.colorManagementPrefs(e=True, renderingSpaceName=render_color_space)
        cmds.colorManagementFileRules('Default', edit=True, colorSpace=input_color_space)

    def run(self, session, environment, context_oid):
        self.set_ocio_config()


OCIOSettings(get_toolbox_for(__file__))
