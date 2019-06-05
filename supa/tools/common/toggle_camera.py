from supa.tools import Tool, get_toolbox_for


class ToggleCamera(Tool):

    WINDOW_NAME = "Go To Frame"

    def __init__(self, toolbox):
        super(ToggleCamera, self).__init__(toolbox)
        self.command = ''
        self.run(None, None, dict())

    def title(self):
        return "Toggle"

    def color(self):
        return 50, 48, 58

    def icon(self):
        return "toggle"

    @classmethod
    def toggle(cls, *args):
        import maya.cmds as cmds

        model_panel = cmds.getPanel(wf=True)
        if cmds.getPanel(wf=True) not in cmds.getPanel(type='modelPanel'):
            raise RuntimeError("Please select a viewer !")
        camera = cmds.modelPanel(model_panel, q=True, camera=True)
        camera = cmds.ls("*%s*" % camera, cameras=True, long=True)[0]
        for existing in cmds.ls(cameras=True, long=True):
            if camera != existing:
                cmds.lookThru(model_panel, existing)
                break

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds
        self.command = cmds.nameCommand('ToggleCamera', annotation="Toggle Camera",
                                        sourceType="python",
                                        command='python("from supa.tools.common.toggle_camera import ToggleCamera; ToggleCamera.toggle()")')
        cmds.hotkey(k='c', alt=True, name='')
        cmds.hotkey(k='c', alt=True, name=self.command)


ToggleCamera(get_toolbox_for(__file__))
