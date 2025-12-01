from maya_tools.src.tools.abstract.am_tool import AMTool


class GetHomonymsTool(AMTool):
    """
    <p>
    <h3>Get Homonyms</h3>
    <br>
    <b><i>
    Query a list of items with the same short name in the scene.
    </b></i>
    </p>
    """
    def title(self):
        return 'Homonyms'

    @property
    def icon_name(self):
        return "homonyms"

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        from smks_core.src.maya.core.nodes.naming.homonyms import sort_homonyms
        from smks_core.src.qt.dialogs.info_dialog import InfoDialog
        message = sort_homonyms()
        info_dialog = InfoDialog(message)
        info_dialog.exec_()
