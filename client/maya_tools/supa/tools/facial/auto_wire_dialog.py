from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class AutoWireDialog(AMTool):
    """
    <p>
    <h3>Auto Wire Dialog</h3>
    <br>
    <b><i>
    Create a Wire system.
    </b></i>
    </p>
    """
    def __init__(self, toolbox):
        super(AutoWireDialog, self).__init__(toolbox)

    def title(self):
        return 'Auto Wire'

    def icon(self):
        return "auto_wire"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(AutoWireDialog, self).run(session, environment, context_oid)

        from maya_tools.supa.lib.py_tools.features.auto_wire.controller import Controller
        my_controller_instance = Controller()
        my_controller_instance.show_view()



AutoWireDialog(get_toolbox_for(__file__))
