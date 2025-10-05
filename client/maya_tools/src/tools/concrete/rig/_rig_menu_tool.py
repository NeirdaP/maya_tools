from maya_tools.src.tools.abstract.am_tool import AMTool


class RigMenuTool(AMTool):
    """<p><h3>Rig Menu</h3></p><br>"""
    _icon_name = "rig_menu"

    def title(self):
        return self.__class__.__name__

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        print("Done")
