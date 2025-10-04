from maya_tools.src.tools.abstract.tool import Tool


class ToggleCameraTool(Tool):
    _icon_name = "toggle"

    WINDOW_NAME = "Go To Frame"
    LAST_CAM = ''

    def __init__(self):
        import maya.utils

        super().__init__()
        self.command = ''
        maya.utils.executeDeferred(lambda *args: self.run())

    def title(self):
        return "Toggle"

    def color(self):
        return 50, 48, 58

    @classmethod
    def get_current_camera(self):
        import maya.cmds as cmds

        model_panel = cmds.getPanel(wf=True)
        if cmds.getPanel(wf=True) not in cmds.getPanel(type='modelPanel'):
            raise RuntimeError("Please select a viewer !")
        camera = cmds.modelPanel(model_panel, q=True, camera=True)
        camera = (cmds.listRelatives(
            camera, allDescendents=True, fullPath=True) or []) + [camera]
        camera = [cmds.ls("%s" % c, cameras=True, long=True) for c in camera]
        camera = [c[0] for c in camera if c]
        if camera:
            camera = camera[0]
        else:
            camera = cmds.ls("*", cameras=True, long=True)[0]
        return camera

    @classmethod
    def toggle(cls, *args):
        import maya.cmds as cmds

        model_panel = cmds.getPanel(wf=True)
        camera = cls.get_current_camera()
        if 'persp' not in camera.lower():
            cls.LAST_CAM = camera
            for existing in cmds.ls(cameras=True, long=True):
                if 'persp' in existing.lower():
                    cmds.lookThru(model_panel, existing)
                    break
        else:
            if cls.LAST_CAM:
                cmds.lookThru(model_panel, cls.LAST_CAM)
                return
            for existing in cmds.ls(cameras=True, long=True):
                if camera != existing:
                    cmds.lookThru(model_panel, existing)
                    break

    def run(self):
        import maya.cmds as cmds
        command = ';'.join([
            'from maya_tools.src.concrete.common.toggle_camera import ToggleCamera',
            'ToggleCamera.toggle()'])
        self.command = cmds.nameCommand(
            'ToggleCamera', annotation="Toggle Camera", sourceType="python",
            command='python("{}")'.format(command))
        cmds.hotkey(k='c', alt=True, name='')
        cmds.hotkey(k='c', alt=True, name=self.command)
