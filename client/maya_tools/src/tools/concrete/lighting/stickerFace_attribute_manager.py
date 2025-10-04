"""stickerFace Attribute Tool."""
from maya_tools.src.tools.abstract.am_tool import AMTool


class StickerFaceAttributeManager(AMTool):
    """
    <p>
    <h3>Sticker Face Attribute</h3>
    <br>
    <b><i>
    Open Sticker Face Attribute Manager
    </i></b>
    </p>
    """
    _icon_name = "stickerface_v"

    def title(self):
        """Define title."""
        return 'SF Attr'

    def color(self):
        """Define color."""
        return self.ToolColor.GREEN

    def run(self):

        from maya_tools.src.third_party.raphael_scripts.rbLib.UI import (
            stickerFace_attribute_manager)

        controller = stickerFace_attribute_manager.Controller()
        controller.view.window.show()
