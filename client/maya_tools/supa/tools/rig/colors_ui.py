from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class ColorsUi(AMTool):
    """
    <p>
    <h3>Colors Ui</h3>
    <br>
    <b><i>
    Set auto displayOverrideColor index on selected items' shapes
    </i></b>
    </p>
    """
    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "colors"

    def color(self):
        return self.get_color('green')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        import pymel.core as pm
        from smks_core.src.maya.rigging.display import set_auto_color
        set_auto_color(pm.ls(sl=True))


ColorsUi(get_toolbox_for(__file__))
