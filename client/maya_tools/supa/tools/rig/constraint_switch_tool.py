from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class ConstraintSwitchDialogTool(AMTool):
    """
    <p>
    <h3>Constraint Switch</h3>
    <br>
    <b><i>
    Perform a Space Switch with any given Constraint type between provided
    items.
    </i></b>
    </p>
    <br>
    """
    facade = None

    def title(self):
        return 'ConstSwitch'

    def icon(self):
        from maya_tools.supa.lib.py_tools.features.constraint_switch._view import (
            ConstraintSwitchMayaWidget)
        return ConstraintSwitchMayaWidget.icon_name

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from maya_tools.supa.lib.py_tools.features.constraint_switch.facade import (
            ConstraintSwitchToolFacade)
        self.facade = ConstraintSwitchToolFacade()
        self.facade.run()


ConstraintSwitchDialogTool(get_toolbox_for(__file__))
