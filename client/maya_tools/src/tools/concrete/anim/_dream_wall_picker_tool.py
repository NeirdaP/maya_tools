from maya_tools.src.tools.abstract.am_tool import AMTool
from maya_tools.src.tools.utils import add_third_party_to_sys_path


class DreamWallPickerTool(AMTool):
    """
    <p>
    <h3>DreamWall Picker</h3>
    <br>
    <b><i>Show the DreamWall Picker interface</i></b>
    </p>
    """
    _icon_name = "dwpicker"

    def title(self):
        """Define title."""
        return 'DreamWall'

    def color(self):
        """Define color."""
        return self.ToolColor.ORANGE

    def run(self):
        """Run tool."""
        super().run()

        add_third_party_to_sys_path('dwpicker')
        import dwpicker
        dwpicker.show()
