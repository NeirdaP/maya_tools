from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class RigWheelDialogTool(AMTool):
    """
    <p>
    <h3>Colors Ui</h3>
    <br>
    <b><i>
    Set auto displayOverrideColor index on selected items' shapes
    </i></b>
    </p>
    """
    def __init__(self, toolbox):
        super(RigWheelDialogTool, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return 'wheel'

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(RigWheelDialogTool, self).run(session, environment, context_oid)
        from supa.lib.py_tools.features.rig_wheel import Model
        from supa.lib.py_tools.features.rig_wheel import Dialog as View
        from supa.lib.py_tools.features.rig_wheel import Controller

        model = Model()
        view = View()
        controller = Controller(model, view)


RigWheelDialogTool(get_toolbox_for(__file__))
