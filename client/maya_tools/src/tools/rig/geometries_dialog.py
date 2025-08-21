from maya_tools.src.tools import get_toolbox_for
from maya_tools.src.tools.am_tool import AMTool


class GeometriesDialogTool(AMTool):
    """
    <p>
    <h3>Geometries Dialog</h3>
    <br>
    <b><i>
    Toolbox to deal with inMesh outMesh connections more easily.
    </b></i>
    </p>
    """
    _facade = None

    def title(self):
        return 'Geometries'

    def icon(self):
        return "geometries_dialog"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from smks_core.api.geometries_tool.geometries_facade import (
            GeometriesFacade)

        self._facade = GeometriesFacade()
        self._facade.run()


GeometriesDialogTool(get_toolbox_for(__file__))
