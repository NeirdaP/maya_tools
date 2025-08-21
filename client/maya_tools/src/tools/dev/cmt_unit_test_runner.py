from maya_tools.src.tools import get_toolbox_for
from maya_tools.src.tools.am_tool import AMTool


class CMTUnitTestRunnerTool(AMTool):
    """
    <p>
    <h3>CMT Unit Test Runner Interface</h3>
    <br>
    <b><i>Show the CMT Unit Test Runner Interface from Chad Vernon</i></b>
    </p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super().__init__(toolbox)

    def title(self):
        """Define title."""
        return 'Unit Tests'

    def icon(self):
        """Define icon."""
        return "cmt"

    def color(self):
        """Define color."""
        return self.get_color('orange')

    def run(self, session, environment, context_oid):
        """Run tool."""
        super().run(session, environment, context_oid)
        # import sys
        import os
        from maya_tools.src.tools.constants import THIRD_PARTIES_DIR

        third_party_root_path = os.path.dirname(THIRD_PARTIES_DIR.__file__)
        from smks_core.src.python.environments import add_path_to_env_var
        cmt_root_path = os.path.join(third_party_root_path, 'cmt')
        cmt_maya_path = cmt_root_path.replace('\\', '/')
        try:
            add_path_to_env_var(cmt_maya_path, 'MAYA_MODULE_PATH')
        except ValueError as e:
            print(str(e))


CMTUnitTestRunnerTool(get_toolbox_for(__file__))
