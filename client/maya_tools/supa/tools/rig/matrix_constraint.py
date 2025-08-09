
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class MatrixConstraint(AMTool):
    """
    <p>
    <h3>Matrix Constraint</h3>
    <br>
    <b><i>
    Perform a MatrixConstraint between selected items.
    Select leader item first and follower items last.
    </i></b>
    </p>
    <br>
    """
    def title(self):
        return 'MX_Constr'

    def icon(self):
        return 'constraint'

    def color(self):
        return self.get_color('yellow')
        # return 100, 240, 100

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from smks_core.src.qt.dialogs.matrix_constraint_dialog import (
            MatrixConstraintWidget)
        ui = MatrixConstraintWidget()
        ui.show()


MatrixConstraint(get_toolbox_for(__file__))
