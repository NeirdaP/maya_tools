from maya_tools.src.tools.abstract.am_tool import AMTool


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
    _icon_name = "geometries_dialog"
    _facade = None

    def title(self):
        return 'Geometries'

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        from smks_core.api.geometries_tool.geometries_facade import (
            GeometriesFacade)

        self._facade = GeometriesFacade()
        self._facade.run()
