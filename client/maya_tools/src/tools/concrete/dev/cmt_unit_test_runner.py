from maya_tools.src.tools.abstract.am_tool import AMTool


class CMTUnitTestRunnerTool(AMTool):
    """
    <p>
    <h3>CMT Unit Test Runner Interface</h3>
    <br>
    <b><i>Show the CMT Unit Test Runner Interface from Chad Vernon</i></b>
    </p>
    """

    _icon_name = 'cmt'

    def title(self):
        """Define title."""
        return 'Unit Tests'

    def color(self):
        """Define color."""
        return self.ToolColor.ORANGE

    def run(self):
        """Run tool."""
        super().run()
        # import sys
        import os
        from maya_tools.src.constants import THIRD_PARTIES_DIR

        third_party_root_path = os.path.dirname(THIRD_PARTIES_DIR.__file__)
        from smks_core.src.python.environments import add_path_to_env_var
        cmt_root_path = os.path.join(third_party_root_path, 'cmt')
        cmt_maya_path = cmt_root_path.replace('\\', '/')
        try:
            add_path_to_env_var(cmt_maya_path, 'MAYA_MODULE_PATH')
        except ValueError as e:
            print(str(e))
