from supa.tools import Tool, get_toolbox_for


class RenderThumbnailState(Tool):
    """
    <h3>Enable/Disable Auto Render Thumbnail</h3>
    """

    def title(self):
        return "Auto Thumb."

    def color(self):
        return 66, 0, 120

    def renderThumbnailState(self):
        import maya.cmds as cmds
        cmds.renderThumbnailUpdate(not cmds.renderThumbnailUpdate(q=True))
        state = 'ON' if cmds.renderThumbnailUpdate(q=True) else 'OFF'

        cmds.confirmDialog(title='Thumbnail State', message='Thumbnail Update is : ' + state,
                           button=['Ok'], defaultButton='Ok')

    def run(self, session, environment, context_oid):
        self.renderThumbnailState()


RenderThumbnailState(get_toolbox_for(__file__))

