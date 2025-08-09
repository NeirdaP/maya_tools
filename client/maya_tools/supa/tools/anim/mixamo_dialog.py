"""Actorize Tool."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class MixamoDialog(AMTool):
    """
    <p>
    <h3>Mixamo Dialog</h3>
    <br>
    <b><i>Show the Mixamo Tools interface dialog</i></b>
    </p>
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(MixamoDialog, self).__init__(toolbox)
        self._model = None
        self.controller = None

    @property
    def model(self):
        if not self._model:
            from maya_tools.supa.lib.py_tools.features.mixamo_tools import \
                mixamo_tools_dialog
            self._model = mixamo_tools_dialog.MixamoToolsDialogModel()
        return self._model

    def title(self):
        """Define title."""
        return 'Mixamo'

    def icon(self):
        """Define icon."""
        return "mixamo_dialog"

    def color(self):
        """Define color."""
        return self.get_color('orange')
        # return 240, 220, 0

    def run(self, session, environment, context_oid):
        """Run tool."""
        super(MixamoDialog, self).run(session, environment, context_oid)
        from maya_tools.supa.lib.py_tools.features.mixamo_tools import mixamo_tools_dialog
        self.controller = mixamo_tools_dialog.MixamoToolsWidget(self.model)
        self.controller.show()


MixamoDialog(get_toolbox_for(__file__))
