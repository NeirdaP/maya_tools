"""Facial Ui Module."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class SelectStickerFaceConfigNulls(AMTool):
    """
    <p><h3>Select StickerFace config Nulls<br></h3>
    <b><i>
    Helps exporting StickerFace controllers config with pose manager like
    Studio Library.
    </i></h3></p>
    """

    def __init__(self, toolbox):
        """Constructor."""
        super().__init__(toolbox)
        self._model = None

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "select"

    def color(self):
        return self.get_color('yellow')
        # return 255, 255, 0

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)

        from smks_core.src.maya.rigging.stickerface_tools import (
            select_config_nulls)
        select_config_nulls()


SelectStickerFaceConfigNulls(get_toolbox_for(__file__))
