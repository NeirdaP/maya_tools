
from smks_core.src.logging import LOGGER

from smks_core.src.maya.rigging.cam import rig_cams
from smks_core.src.maya.selection.pymel import get_selected_cameras
from smks_core.src.pipe.kabaret.burrow.assets import get_asset, get_asset_name

from smks_core.src.python.properties import model_property
from supa.lib.py_tools.base_mvc_pattern.controller import BaseMVCController

from supa.lib.py_tools.qt.decorators import show_error_dialog

from supa.lib.py_tools.features.rig_cam.view import ConfirmDialog


class RigCamController(BaseMVCController):
    def __init__(self, model, view):
        super().__init__(model, view)
        self.view.set_controller(self)

        self.print_model()
        self.view.show()

    ui_add_aim = model_property('ui_add_aim', False)

    @show_error_dialog
    def rig_cams(self):
        selected_cameras = get_selected_cameras()
        cam_dialog = ConfirmDialog(selected_cameras)
        if cam_dialog.exec_():
            LOGGER.info('rigging cams...')
            asset = get_asset()
            asset_name = get_asset_name(asset)
            rig_cams(asset=asset_name, cams=selected_cameras,
                     aim_system=self.ui_add_aim)
            LOGGER.info('Successfully created Cam Rig.')
