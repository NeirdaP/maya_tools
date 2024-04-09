from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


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
    def __init__(self, toolbox):
        super(ColorsUi, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "colors"

    def color(self):
        return self.get_color('green')
        # return 0, 255, 0

    def run(self, session, environment, context_oid):
        super(ColorsUi, self).run(session, environment, context_oid)
        from smks_core.maya.rigging import display as rig_display
        import pymel.core as pm
        rig_display.set_auto_color(pm.ls(sl=True))


ColorsUi(get_toolbox_for(__file__))
