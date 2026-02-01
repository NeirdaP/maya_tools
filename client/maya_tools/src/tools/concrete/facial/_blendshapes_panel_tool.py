"""Blendshapes Panel Module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class BlendshapesPanelTool(AMTool):
    """<p><h3>Blendshapes Panel</h3></p><br>"""
    _icon_name = "blendshape"

    facade = None

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        from maya_tools.src.lib.py_tools.features.blendshapes_panel.facade\
            import BlendshapesPanelFacade
        self.facade = BlendshapesPanelFacade()
        self.facade.run()
