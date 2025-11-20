from maya_tools.src.tools.abstract.am_tool import AMTool


class MatrixConstraintTool(AMTool):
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
    _icon_name = 'constraint'

    def title(self):
        return 'MX_Constr'

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        from smks_core.src.qt.dialogs.matrix_constraint_dialog import (
            MatrixConstraintMayaWidget)
        ui = MatrixConstraintMayaWidget()
        ui.show()
