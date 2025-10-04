from maya_tools.src.tools.abstract.tool import Tool


class Spell(Tool):

    def title(self):
        return "SPL2"

    def icon(self):
        return "spell"

    def color(self):
        return self.ToolColor.BLUE

    def run(self):
        # import imp
        from .spl.spl_window import supaPoseLib_call as spl_call

        # imp.reload(spl_call)
        spl_call.spl_run()
