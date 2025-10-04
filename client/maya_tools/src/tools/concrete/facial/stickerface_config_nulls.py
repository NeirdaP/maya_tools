"""Facial Ui Module."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class SelectStickerFaceConfigNulls(AMTool):
    """
    <p><h3>Select StickerFace config Nulls<br></h3>
    <b><i>
    Helps exporting StickerFace controllers config with pose manager like
    Studio Library.
    </i></h3></p>
    """
    _icon_name = "select"

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()

        from smks_core.src.maya.rigging.stickerface_tools import (
            select_config_nulls)
        select_config_nulls()
