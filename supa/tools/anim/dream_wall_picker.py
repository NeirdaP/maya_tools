from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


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
        super(DreamWallPicker, self).__init__(toolbox)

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
        super(DreamWallPicker, self).run(session, environment, context_oid)

        from supa import third_party
        import sys
        import os
        root_path = os.path.dirname(third_party.__file__)
        dwpicker_path = os.path.join(root_path, 'dwpicker')
        print(dwpicker_path)
        if dwpicker_path not in sys.path:
            sys.path.append(dwpicker_path)

        from . import dream_wall_picker
        dream_wall_picker.show()


DreamWallPicker(get_toolbox_for(__file__))


