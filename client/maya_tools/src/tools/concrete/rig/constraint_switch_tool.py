
from maya_tools.src.lib.py_tools.features.constraint_switch.facade import (
    ConstraintSwitchToolFacade)
from maya_tools.src.tools.abstract.am_tool import AMTool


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
    _icon_name = ConstraintSwitchToolFacade.icon_name
    facade = None

    def title(self):
        return 'ConstSwitch'

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        from maya_tools.src.lib.py_tools.features.constraint_switch.facade\
            import ConstraintSwitchToolFacade
        self.facade = ConstraintSwitchToolFacade()
        self.facade.run()
