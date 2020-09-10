from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class MatrixConstraint(AMTool):
    """<p><h3>Select destination items and a source item last.</h3></p><br>"""
    def __init__(self, toolbox):
        super(MatrixConstraint, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return 'constraint'

    def color(self):
        return 100, 240, 100

    def run(self, session, environment, context_oid):
        super(MatrixConstraint, self).run(session, environment, context_oid)
        from supa.tools.lib.py_tools.ui.blocs import matrix_constraint_ui
        ui = matrix_constraint_ui.MatrixConstraintUi()
        ui.show()


MatrixConstraint(get_toolbox_for(__file__))
