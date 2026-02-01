from maya_tools.src.lib.py_tools.features.blendshapes_panel.view import (
    BlendshapesPanelMayaWidget)
from maya_tools.src.lib.py_tools.features.blendshapes_panel.model import (
    BlendshapesModel)
from smks_core.src.exceptions import SupaException
from smks_core.src.maya.core.nodes.dag.shapes.poly_meshes.utils import (
    is_mesh_symmetric)
from smks_core.src.maya.core.nodes.maya_scene_context import MayaSceneContext
from smks_core.src.maya.ui.messages import display_hud_message
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.dialogs.message_dialog import MessageDialog
from smks_core.src.qt.observer_pattern import connect_signals_to_slots


class NonSymmetricMeshError(SupaException):
    pass


class BlendshapesPanelController:

    def __init__(self,
                 model: BlendshapesModel,
                 view: BlendshapesPanelMayaWidget):
        self._model = model
        self._view = view

        self._maya_scene = MayaSceneContext()

        signal_to_slot = {
            view.symmetry_axis_changed: model.set_symmetry_axis_name,
            view.check_symmetry_clicked: self._check_symmetry,
        }
        connect_signals_to_slots(signal_to_slot)

    @property
    def model(self) -> BlendshapesModel:
        return self._model

    @property
    def view(self) -> BlendshapesPanelMayaWidget:
        return self._view

    @property
    def maya_scene(self):
        return self._maya_scene

    @property
    def selected_mesh(self) -> str | None:
        selected_msh_names = self.maya_scene.selected_msh_names
        if selected_msh_names:
            return selected_msh_names[0]
        return None

    @property
    def symmetry_axis_name(self):
        return self.model.symmetry_axis_name

    def run(self):
        self.view.show()

    @show_error_dialog
    def _check_symmetry(self):
        mesh = self.selected_mesh
        symmetry_axis = self.symmetry_axis_name
        if not isinstance(mesh, str):
            raise ValueError(f"Expected a mesh, got: {mesh}.")
        if not isinstance(symmetry_axis, str):
            raise ValueError(f"Expected a symmetry_axis, got: {symmetry_axis}")
        errors = is_mesh_symmetric(mesh, symmetry_axis)
        if errors:
            raise NonSymmetricMeshError(f"Found {len(errors)} non-symmetric "
                                        f"vertices: {errors}")
        message = f"{mesh} is symmetrical."
        display_hud_message(message)
        dialog = MessageDialog(message)
        dialog.exec_()
