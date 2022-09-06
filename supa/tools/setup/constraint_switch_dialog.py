from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class ConstraintSwitchDialog(AMTool):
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

    def __init__(self, toolbox):
        super(ConstraintSwitchDialog, self).__init__(toolbox)
        self.controller = None

    def title(self):
        return 'constraint_switch'

    def icon(self):
        return 'constraint_switch'

    def color(self):
        return self.get_color('yellow')
        # return 100, 240, 100

    def run(self, session, environment, context_oid):
        super(ConstraintSwitchDialog, self).run(session, environment, context_oid)
        import traceback
        try:
            from supa.lib.py_tools.features.constraint_switch import Model
            from supa.lib.py_tools.features.constraint_switch import Dialog
            from supa.lib.py_tools.features.constraint_switch import Controller

            model = Model()
            view = Dialog()
            self.controller = Controller(model, view)
        except Exception:
            traceback.print_exc()


ConstraintSwitchDialog(get_toolbox_for(__file__))
