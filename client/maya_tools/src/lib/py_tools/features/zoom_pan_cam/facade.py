from maya import cmds

from maya_tools.src.lib.py_tools.features.zoom_pan_cam._utils import (
    get_current_camera)
from smks_core.src.logging.singletons import LOGGER


class ZoomPanCamToolFacade:
    _WINDOW_NAME = 'ZoomPanCam'

    def __init__(self):
        self._camera = None
        self._win = None

    @property
    def window_name(self):
        return self._WINDOW_NAME

    @property
    def camera(self):
        return self._camera

    @property
    def win(self):
        return self._win

    def run(self):
        try:
            LOGGER.info('Getting current camera')
            self._camera = get_current_camera()
            LOGGER.info(f'self.camera: {self.camera}')
        except Exception as e:
            LOGGER.warning(f'Unable to get camera: {e}')
            cmds.confirmDialog(title='Fail', message=str(e), button=['Ok'],
                               defaultButton='Ok', dismissString='Ok')
            return

        self.close()
        self._win = cmds.window(self.window_name, titleBarMenu=True,
                               retain=True, menuBar=True,
                               title=self.window_name, rtf=True)
        w_width = 200
        w_height = 150
        cmds.window(self.win, e=True, w=w_width, h=w_height)

        cmds.columnLayout(adjustableColumn=True)

        form = cmds.columnLayout(adjustableColumn=True)
        cmds.text(w=w_width, h=20, l='Control', enableBackground=True,
                  backgroundColor=(0.2, 0.2, 0.2), fn='boldLabelFont')
        overscan_field = cmds.attrFieldSliderGrp(label="overscan",
                min=0.01, max=2, at=self.camera + ".overscan", parent=form)
        horizontal_offset_field = cmds.attrFieldSliderGrp(
                label="Horizontal Offset", min=-1, max=1,
                at=self.camera + ".horizontalFilmOffset", parent=form)
        vertical_offset_field = cmds.attrFieldSliderGrp(
                label="Vertical Offset", min=-1, max=1,
                at=self.camera + ".verticalFilmOffset", parent=form)
        cmds.setParent('..')
        cmds.separator(h=10)

        layout = cmds.columnLayout(adjustableColumn=True, columnAlign='center')
        cmds.button('RESET', w=w_width / 2, h=40, command=self.reset,
                    parent=layout)

        # Show Windows
        cmds.showWindow(self.win)
        # Resize Windows
        cmds.window(self.win, edit=True)
        return self.win

    def close(self, *args):
        LOGGER.info(f'Closing window: {self.window_name}...')
        try:
            if cmds.window(self.window_name, q=True, exists=True):
                cmds.showWindow(self.window_name)
                cmds.deleteUI(self.window_name)
        except Exception as e:
            LOGGER.warning(str(e))
            pass
        try:
            if self.win:
                LOGGER.info(f'self.win: {self.win}')
                cmds.showWindow(self.win)
                cmds.deleteUI(self.win)
        except Exception as e:
            LOGGER.warning(str(e))
            pass

    def reset(self, *args):
        cmds.setAttr(self.camera + '.overscan', 1)
        cmds.setAttr(self.camera + '.horizontalFilmOffset', 0)
        cmds.setAttr(self.camera + '.verticalFilmOffset', 0)