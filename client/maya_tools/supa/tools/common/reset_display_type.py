
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class ResetDisplayType(AMTool):
    """
    <p><h3>
    Reset to (Normal: 0) the display type of every shape and transform in the
    scene.
    </h3></p><br>
    """
    def __init__(self, toolbox):
        super().__init__(toolbox)

    def title(self):
        # return self.__class__.__name__
        return 'Rst_DispTyp'

    def icon(self):
        return "normal_display"

    def color(self):
        return 220, 220, 0

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from smks_core.src.maya.display import (get_items_with_display_type,
                                                set_items_display_type)
        results = get_items_with_display_type()
        set_items_display_type(results, 0, ignore_disabled=False)


ResetDisplayType(get_toolbox_for(__file__))
