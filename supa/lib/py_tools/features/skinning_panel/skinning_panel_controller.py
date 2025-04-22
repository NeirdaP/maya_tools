from maya import cmds as mc

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.deformers.skin_clusters.utils import (
    export_skin_weights_to_file)
from smks_core.src.python.file_paths import check_file_exists
from smks_core.src.python.observer_pattern import connect_signals_to_slots
from smks_core.src.python.time import measure_elapsed_time
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.dialogs.confirm_dialog import ConfirmDialog
from supa.lib.py_tools.features.skinning_panel.dialogs.skinning_dialog import (
    SkinningDialog)
from supa.lib.py_tools.features.skinning_panel.skin_view_model import (
    SkinViewModel)
from supa.lib.py_tools.shared_controllers.skin_view_controller import (
    SkinViewController)


class SkinningPanelController(SkinViewController):
    def __init__(self, model: SkinViewModel, view: SkinningDialog):
        super().__init__(model, view)

        # Initialize view from model
        view.set_surface_association(model.surface_association)

        view.initialize_influence_association_choices(
                model.influence_association_choices)
        view.set_influence_association1_index(
                model.influence_association1_index)
        view.set_influence_association2_index(
                model.influence_association2_index)
        view.set_influence_association3_index(
                model.influence_association3_index)

        view.set_pre_inter(model.pre_inter)
        view.set_post_inter(model.post_inter)

        self._signals_to_slot = {
            view.surface_association_changed: model.set_surface_association,
            view.influence_association1_index_changed:
                model.set_influence_association1,
            view.influence_association2_index_changed:
                model.set_influence_association2,
            view.influence_association3_index_changed:
                model.set_influence_association3,
            view.create_skin_proxy_clicked: self.create_skin_proxy,
            view.create_unique_skin_cluster_duplicate_clicked:
                self.create_unique_skin_cluster_duplicate,
            view.create_new_dest_skin_cluster_clicked:
                self.create_new_dest_skin_cluster,
            view.set_skin_cluster_geometry_clicked:
                self.set_skin_cluster_geometry,
            view.import_skin_clicked: self.import_skin,
            view.copy_skin_clicked: model.copy_skin,
            view.mirror_skin_clicked: model.mirror_skin,
        }
        connect_signals_to_slots(self._signals_to_slot)

    # region Public Methods
    @show_error_dialog
    def create_unique_skin_cluster_duplicate(self):
        self._model.create_unique_skin_cluster_duplicate()

    @show_error_dialog
    def create_new_dest_skin_cluster(self):
        self._model.create_new_dest_skin_cluster()

    @show_error_dialog
    def create_skin_proxy(self):
        self._model.create_skin_proxy()

    @show_error_dialog
    def set_skin_cluster_geometry(self, geometry):
        """Get skin file path for export."""
        self._model.set_skin_cluster_geometry(geometry)  # update model
        self._view.set_skin_cluster_geometry(geometry) # update view

    @show_error_dialog
    def import_skin(self):
        """
        Import skin weights from Json file located at "Import / Export file
        path" onto selected "Single Item" deformer history. A skinCluster node
        will be created for it if none deforms it yet.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        self._model.import_skin()

    @show_error_dialog
    @measure_elapsed_time
    def export_skin(self):
        """
        Export skin Weights into a Json file at given Import / Export file path
        file path may be incremented if "Incremental Export" is checked.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """

        if check_file_exists(self._model.file_export_path):
            message = "File Already Exists.\nDo you want to override it?"
            LOGGER.warning(message)
            confirm_dialog = ConfirmDialog(message)
            if not confirm_dialog.exec_():
                raise RuntimeError('Export aborted by user.')

        self._model.export_skin()

    @show_error_dialog
    def export_skin_weights_from_selected(self):
        super().export_skin_weights_from_selected()

    @show_error_dialog
    def import_skin_weight_on_selected(self):
        super().import_skin_weight_on_selected()

    def reset(self):
        return self.xport_path_controller.reset()

    def browse(self):
        self._file_path = self.xport_path_controller._browse()
        LOGGER.info(f'self.file_path: {self.file_path}')
        return self.file_path
    # endregion

    # region Private Methods
    def _export_skin(self, file_path=None):
        item = self.deformable_item
        if not file_path:
            file_path = self.file_path
        export_skin_weights_to_file(item, file_path)

        return True

    def _run_export_skin(self):
        """Export skin weights."""
        # file_path = self._get_file_path()
        if check_file_exists(self._model.file_path):
            message = "File Already Exists.\nDo you want to override it?"
            LOGGER.warning(message)
            confirm_dialog = ConfirmDialog(message)
            if not confirm_dialog.exec_():
                LOGGER.warning('Export cancelled.')
                return False
        mc.evalDeferred(self._export_skin)
    # endregion
