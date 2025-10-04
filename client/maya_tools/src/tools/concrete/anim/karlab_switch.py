from maya_tools.src.tools.abstract.am_tool import AMTool


class KarlabSwitch(AMTool):
    """"
    <p><h3>Karlab Ik-Fk Switch Dialog</h3></p>
    """
    _icon_name = "karlab"

    def color(self):
        return self.ToolColor.BLUE

    def run(self):
        super(KarlabSwitch, self).run()
        from maya_tools.src.third_party.karlab.klab_ikFkSwitch import (
            ikFkSwitchUi)
        ikFkSwitchUi()

        print("Done")
