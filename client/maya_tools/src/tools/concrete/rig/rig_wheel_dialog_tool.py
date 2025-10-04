from maya_tools.src.tools.abstract.am_tool import AMTool
from maya_tools.src.lib.py_tools.features.rig_wheel.facade import (
    RigWheelFacade)


class RigWheelDialogTool(AMTool):
    """
    <p>
    <h3>Rig Wheel Dialog</h3>
    <br>
    <b><i>
    Rig Auto Rool feature for Wheels
    </i></b>
    </p>
    """
    _icon_name = RigWheelFacade.icon_name
    facade = None

    def title(self):
        return 'Rig Wheel'

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        self.facade = RigWheelFacade()
        self.facade.run()
