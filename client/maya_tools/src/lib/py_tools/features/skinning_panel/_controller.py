from pathlib import Path

from smks_core.src.logging.singletons import LOGGER

from smks_core.src.qt.observer_pattern import connect_signals_to_slots
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.signals import ItemChange
from maya_tools.src.lib.py_tools.features.skinning_panel.dialogs.skinning_dialog import (
    SkinningWidget)
from smks_core.src.maya_qt.skin_view_model import SkinViewModel
from smks_core.src.shared_controllers.skin_view_controller import (
    SkinViewController)


class SkinningPanelController(SkinViewController):
    def __init__(self, model: SkinViewModel, view: SkinningWidget):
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
            view.copy_skin_clicked  : self._copy_skin,
            view.mirror_skin_clicked: model.mirror_skin,
            view.copy_skin_vertices_clicked: self.copy_skin_vertices,
            view.set_source_skin_cluster_clicked:
                self.set_source_geometry_from_selection,
            view.set_dest_skin_cluster_clicked:
                self.set_destination_geometry_from_selection,
            view.generate_unique_skin_cluster_clicked:
                self.create_unique_skin_cluster_duplicate,
            view.create_new_skin_cluster_clicked:
                self.create_new_dest_skin_cluster,
            view.create_skin_proxy_clicked: self.create_skin_proxy,
            view.create_unique_skin_cluster_duplicate_clicked:
                self.create_unique_skin_cluster_duplicate,
            view.create_new_dest_skin_cluster_clicked:
                self.create_new_dest_skin_cluster,
            view.set_skin_cluster_geometry_clicked:
                self.set_skin_cluster_geometry,
            view.deformable_item_changed: self._set_deformable_item,
            view.file_path_changed: self._set_ie_file_path,
            view.import_skin_from_path_clicked: self._import_skin,
            view.export_skin_to_path_clicked: self._export_skin,

            view.import_skin_weights_on_selected_clicked:
                self.import_skin_weight_on_selected,
            view.export_skin_weights_from_selected_clicked:
                self.export_skin_weights_from_selected,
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

    def _set_deformable_item(self, item_change: ItemChange):
        """Extract the item from the signal and pass it down to the model"""
        self._model.set_skin_cluster_geometry(item_change.value)

    def _set_ie_file_path(self, file_path: Path):
        self._model.set_ie_file_path(file_path)

    @show_error_dialog
    def _import_skin(self):
        """
        Import skin weights from Json file located at "Import / Export file
        path" onto selected "Single Item" deformer history. A skinCluster node
        will be created for it if none deforms it yet.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        LOGGER.info('Importing skin...')
        self._model.import_skin()

    @show_error_dialog
    def export_skin_weights_from_selected(self, skin_data_directory:Path):
        super().export_skin_weights_from_selected(skin_data_directory)

    @show_error_dialog
    def import_skin_weight_on_selected(self, skin_data_directory: Path):
        super().import_skin_weight_on_selected(skin_data_directory)

    def reset(self):
        return self.xport_path_controller.reset()

    def browse(self):
        self._file_path = self.xport_path_controller._browse()
        LOGGER.info(f'self.file_path: {self.file_path}')
        return self.file_path
    # endregion

    # region Private Methods
    @show_error_dialog
    def _export_skin(self):
        """
        Export skin Weights into a Json file at given Import / Export file path
        file path may be incremented if "Incremental Export" is checked.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        LOGGER.info('Exporting skin weights...')
        self._model.export_skin()
    # endregion
