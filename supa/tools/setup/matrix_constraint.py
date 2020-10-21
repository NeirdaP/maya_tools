from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class MatrixConstraint(AMTool):
    """
    <p>
    <h3>Matrix Constraint</h3>
    <br>
    <b><i>
    Perfrom a MatrixConstraint between selected items.
    Select leader item first and follower items last.
    </i></b>
    </p>
    <br>
    """
    def __init__(self, toolbox):
        super(MatrixConstraint, self).__init__(toolbox)

    def title(self):
        return 'MX_Constr'

    def icon(self):
        return 'constraint'

    def color(self):
        return self.get_color('yellow')
        # return 100, 240, 100

    def run(self, session, environment, context_oid):
        super(MatrixConstraint, self).run(session, environment, context_oid)
        from supa.lib.py_tools.qt.widgets import matrix_constraint_ui
        ui = matrix_constraint_ui.MatrixConstraintUi()
        ui.show()


MatrixConstraint(get_toolbox_for(__file__))
