from maya_tools.src.tools.abstract.am_tool import AMTool


class AMWipePlugins(AMTool):
    _icon_name = "am_wipe"
    def title(self):
        return "AM Wipe"

    def color(self):
        return self.ToolColor.RED

    def run(self):
        super().run()
        from smks_core.src.maya.plugins import wipe_plugins
        wipe_plugins()
