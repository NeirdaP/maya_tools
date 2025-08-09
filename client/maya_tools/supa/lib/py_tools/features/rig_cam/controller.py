from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType

from smks_core.src.maya.rigging.cam import rig_cams
from smks_core.src.maya.pymel_scene import (get_selected_cameras,
                                            get_selected_items_of_shape_type)
from smks_core.src.pipe.api import (get_asset_name_from_pipe,
                                    get_asset_from_pipe,
                                    get_bake_set_name_from_pipe)
from smks_core.src.python.observer_pattern import connect_signals_to_slots

from maya_tools.supa.lib.py_tools.base_mvc_pattern.controller import BaseMVCController

from smks_core.src.qt.decorators import show_error_dialog
from maya_tools.supa.lib.py_tools.features.rig_cam.model import RigCamModel

from maya_tools.supa.lib.py_tools.features.rig_cam.view import (ConfirmDialog,
                                                     RigCamMayaWidget)


class RigCamController(BaseMVCController):
    def __init__(self, model: RigCamModel, view: RigCamMayaWidget):
        super().__init__(model, view)

        self._asset = get_asset_name_from_pipe()
        signals_to_slots = {view.add_aim_changed: model.set_add_aim,
                            view.rig_cams_clicked: self._rig_cams}
        connect_signals_to_slots(signals_to_slots)

        view.set_add_aim_state(model.add_aim)

        self.print_model()
        self.view.show()

    @property
    def model(self) -> RigCamModel:
        return self._model

    @property
    def add_aim(self):
        return self.model.add_aim

    @property
    def selected_cameras(self):
        return get_selected_items_of_shape_type(MayaShapeType.CAMERA)

    @show_error_dialog
    def _rig_cams(self):
        selected_cameras = get_selected_cameras()
        cam_dialog = ConfirmDialog(selected_cameras)
        if cam_dialog.exec_():
            LOGGER.info('rigging cams...')
            selection_set_name = get_bake_set_name_from_pipe()

            rig_cams(selection_set_name=selection_set_name,
                     cams=selected_cameras,
                     aim_system=self.add_aim)
            LOGGER.info('Successfully created Cam Rig.')
