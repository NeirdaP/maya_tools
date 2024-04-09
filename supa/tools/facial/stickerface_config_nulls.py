"""Facial Ui Module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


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
        super(SelectStickerFaceConfigNulls, self).__init__(toolbox)
        self._model = None

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "select"

    def color(self):
        return self.get_color('yellow')
        # return 255, 255, 0

    def run(self, session, environment, context_oid):
        super(SelectStickerFaceConfigNulls, self).run(
            session, environment, context_oid)
        from smks_core.maya.rigging import stickerface_tools
        stickerface_tools.select_config_nulls()


SelectStickerFaceConfigNulls(get_toolbox_for(__file__))
