"""stickerFace Attribute Tool."""
from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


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

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(StickerFaceAttributeManager, self).__init__(toolbox)

    def title(self):
        """Define title."""
        return 'SF Attr'

    def icon(self):
        """Define icon."""
        return "stickerface_v"

    def color(self):
        """Define color."""
        return self.get_color('green')
        # return 100, 240, 0

    def run(self, session, environment, context_oid):

        from maya_tools.supa.third_party.raphael_scripts.rbLib.UI import \
            stickerFace_attribute_manager

        controller = stickerFace_attribute_manager.Controller()
        controller.view.window.show()


StickerFaceAttributeManager(get_toolbox_for(__file__))
