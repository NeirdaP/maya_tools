from maya_tools.src.tools.abstract.am_tool import AMTool


class SelectConstraintLeadersTool(AMTool):
    """
    <p>
    <h3>Select Constraint Leaders</h3>
    <br>
    <b><i>
    Select leaders front currently selected constraint nodes
    </i></b>
    </p>
    """
    _icon_name = 'select_constraint_leader'

    def title(self):
        return 'ConstLead'

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        from smks_core.src.maya.core.nodes.constraints.tools.cmds import (
            select_constraint_leaders)
        select_constraint_leaders()
