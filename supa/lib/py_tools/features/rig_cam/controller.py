from smks_core.logging import LOGGER
from smks_core.utils.python.properties import model_property
from supa.lib.py_tools.pattern_templates.abstract_mvc_package.controllers\
    .maya_mvc_controller import MayaMVCController
from smks_core.rigging.cam import rig_cams
from smks_core.pipe import kabaret_tools as kbt
from supa.lib.py_tools.qt import decorators
from .view import ConfirmDialog


class RigCamController(MayaMVCController):
    def __init__(self, model, view):
        super(RigCamController, self).__init__(model, view)
        self.view.set_controller(self)

        self.print_model()
        self.view.show()

    ui_add_aim = model_property('ui_add_aim', False)

    @decorators.notify_user
    def rig_cams(self):
        cam_dialog = ConfirmDialog(self.selected_cameras)
        if cam_dialog.exec_():
            LOGGER.info('rigging cams...')
            rig_cams(
                asset=kbt.get_asset(), cams=self.selected_cameras,
                aim_system=self.ui_add_aim)
            LOGGER.info('Successfully created Cam Rig.')
