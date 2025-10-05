from maya_tools.src.tools.abstract.am_tool import AMTool


class AMMenuTool(AMTool):
    """
    <h3>AM_Menu</h3><br>
    """
    _icon_name = "am_menu"

    def title(self):
        return "AM Menu"

    def color(self):
        return self.ToolColor.RED

    def run(self):
        super().run()
        from smks_core.tests import run
        run()
        print("Done")
