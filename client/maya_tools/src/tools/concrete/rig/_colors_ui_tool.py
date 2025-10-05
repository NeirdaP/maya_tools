from maya_tools.src.tools.abstract.am_tool import AMTool


class ColorsUiTool(AMTool):
    """
    <p>
    <h3>Colors Ui</h3>
    <br>
    <b><i>
    Set auto displayOverrideColor index on selected items' shapes
    </i></b>
    </p>
    """
    _icon_name = "colors"

    def color(self):
        return self.ToolColor.GREEN

    def run(self):
        super().run()
        import pymel.core as pm
        from smks_core.src.maya.rigging.display import set_auto_color
        set_auto_color(pm.ls(sl=True))
