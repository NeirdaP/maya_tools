from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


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

    def __init__(self, toolbox):
        super(ConstraintSwitchDialogTool, self).__init__(toolbox)
        self._model = None
        self._view = None
        self._controller = None

    def title(self):
        return 'ConstSwitch'

    def icon(self):
        from supa.lib.py_tools.features.constraint_switch import Dialog
        return Dialog.icon_name

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(ConstraintSwitchDialogTool, self).run(
            session, environment, context_oid)
        import traceback
        try:
            from supa.lib.py_tools.features.constraint_switch import Model
            from supa.lib.py_tools.features.constraint_switch import Dialog
            from supa.lib.py_tools.features.constraint_switch import Controller

            if not self._model:
                self._model = Model()
            self._view = Dialog()
            self._controller = Controller(self._model, self._view)
        except Exception:
            traceback.print_exc()


ConstraintSwitchDialogTool(get_toolbox_for(__file__))
