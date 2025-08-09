
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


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
    facade = None

    def title(self):
        return 'Rig Wheel'

    def icon(self):
        from maya_tools.supa.lib.py_tools.features.rig_wheel.facade import RigWheelFacade
        return RigWheelFacade.icon_name

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from maya_tools.supa.lib.py_tools.features.rig_wheel.facade import RigWheelFacade
        self.facade = RigWheelFacade()
        self.facade.run()


RigWheelDialogTool(get_toolbox_for(__file__))
