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
        self._model = None

    @property
    def model(self):
        if not self._model:
            from supa.lib.py_tools.features.mixamo_tools import \
                mixamo_tools_dialog
            self._model = mixamo_tools_dialog.MixamoToolsDialogModel()
        return self._model

    def title(self):
        """Define title."""
        return 'DreamWall'

    def icon(self):
        """Define icon."""
        return "dwpicker"

    def color(self):
        """Define color."""
        return self.get_color('orange')
        # return 240, 220, 0

    def run(self, session, environment, context_oid):
        """Run tool."""
        super(DreamWallPicker, self).run(session, environment, context_oid)

        from supa.third_party.dwpicker import dwpicker
        dwpicker.show()


DreamWallPicker(get_toolbox_for(__file__))


