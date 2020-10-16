from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class SelectConstraintLeaders(AMTool):
    """
    <p>
    <h3>Select Constraint Leaders</h3>
    <br>
    <b><i>
    Select leaders front currently selected constraint nodes
    </i></b>
    </p>
    """
    def __init__(self, toolbox):
        super(SelectConstraintLeaders, self).__init__(toolbox)

    def title(self):
        return 'ConstLead'

    def icon(self):
        return "leader"

    def color(self):
        return self.get_color('yellow')
        # return 240, 220, 0

    def run(self, session, environment, context_oid):
        super(SelectConstraintLeaders, self).run(
            session, environment, context_oid)

        from smks_core.utils.maya import constraint
        constraint.select_constraint_leaders()


SelectConstraintLeaders(get_toolbox_for(__file__))
