from maya_tools.src.tools.abstract.tool import Tool


class PrSelectionUiTool(Tool):

    _icon_name = "select"

    def title(self):
        return "prSelectionUi"

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        from maya_tools.src.third_party import prSelectionUi
        prSelectionUi.UI()
