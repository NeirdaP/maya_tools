from maya_tools.src.tools import get_toolbox_for
from maya_tools.src.tools.am_tool import AMTool


class DreamWallPicker(AMTool):
    """
    <p>
    <h3>DreamWall Picker</h3>
    <br>
    <b><i>Show the DreamWall Picker interface</i></b>
    </p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super().__init__(toolbox)

    def title(self):
        """Define title."""
        return 'DreamWall'

    def icon(self):
        """Define icon."""
        return "dwpicker"

    def color(self):
        """Define color."""
        return self.get_color('orange')

    def run(self, session, environment, context_oid):
        """Run tool."""
        super().run(session, environment, context_oid)
        import os
        import sys
        from maya_tools.src.tools.constants import THIRD_PARTIES_DIR

        dwpicker_path = os.path.join(THIRD_PARTIES_DIR, 'dwpicker')
        print(f'dwpicker_path: {dwpicker_path}')
        if dwpicker_path not in sys.path:
            sys.path.append(dwpicker_path)

        import dwpicker
        dwpicker.show()


DreamWallPicker(get_toolbox_for(__file__))


