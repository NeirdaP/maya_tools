# Standard Libraries
import logging
from pathlib import Path

# Core
from smks_core.src.exceptions import SelectionError

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.nodes.naming.utils import get_base_name

# Core - controllers
from smks_core.src.user_utils import get_name_from_user

# Core - Pymel
from smks_core.src.pymel.core.utils import (
    create_unique_skin_cluster_duplicate, add_skin_cluster_to_geometry)

# Core - Qt
from smks_core.src.qt.observer_pattern import connect_signals_to_slots
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.signals import ItemChange

# Pymonk
from pymonk.src.controllers.view_controllers.skin_view_controller import (
    SkinViewController)

# Pymonk - Maya
from pymonk.src.maya.limbs.models.utils import get_selected_limb_models
from pymonk.src.maya.limbs.limb_type_tools import get_selected_limbs
from pymonk.src.maya.utils import create_asset_and_skin_proxy

# Pymonk - Ui
from pymonk.src.pymel.ui.skin_view_model import SkinViewModel

# Local Relative Imports (Maya Tools)
from .dialogs.skinning_maya_widget import SkinningMayaWidget


class SkinningPanelController(SkinViewController):
    def __init__(self, model: SkinViewModel, view: SkinningMayaWidget):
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
            view.create_skin_proxy_clicked: self._create_skin_proxy,
            view.aim_vector_changed: model.set_aim_vector,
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

        view.initialize_aim_vector_index(model.aim_vector_index)

    @property
    def selected_limb_models(self):
        return get_selected_limb_models()

    @property
    def selected_limbs(self):
        return get_selected_limbs()

    @property
    def pre_inter(self):
        return self.model.pre_inter

    @property
    def post_inter(self):
        return self.model.post_inter

    @property
    def aim_vector(self):
        return self.model.aim_vector

    # region Public Methods
    @show_error_dialog
    def create_unique_skin_cluster_duplicate(self):
        source_item = self.source_item
        selected_source_skin_cluster = self.selected_source_skin_cluster
        LOGGER.info(f'{source_item=}')
        LOGGER.info(f'{selected_source_skin_cluster=}')
        create_unique_skin_cluster_duplicate(source_item,
                                             selected_source_skin_cluster)

    @show_error_dialog
    def create_new_dest_skin_cluster(self):
        selected_joints = self.selected_joints
        if not selected_joints:
            raise SelectionError('Please select at least one joint to bind a '
                                 'new SkinCluster to destination geometry.')
        dest_geometry = self.dest_geometry
        selected_joints = self.selected_joints
        add_skin_cluster_to_geometry(dest_geometry, selected_joints)

    def _get_name_from_user(self, prefilled: str=None):
        return get_name_from_user(prefilled, parent=self.view)

    def _get_optional_limb(self):
        selected_limbs = self.selected_limbs
        LOGGER.debug(f'{selected_limbs=}')
        if selected_limbs:
            amount = len(selected_limbs)
            if amount > 1:
                raise ValueError(f'Expected only 1 limb, got {amount}: '
                                 f'{selected_limbs}')
            return selected_limbs[0]
        else:
            return None

    @show_error_dialog
    def _create_skin_proxy(self):
        """
        Create a skin proxy from the selected joints.
        """
        LOGGER.info('Creating skin proxy...')

        LOGGER.setLevel(logging.DEBUG)  # TODO - Remove later /!\
        joints = self.selected_joint_names
        LOGGER.debug(f'{joints=}')

        name = self._get_name_from_user(get_base_name(joints[0]))
        LOGGER.debug(f'{name=}')

        pre_inter = self.pre_inter
        LOGGER.debug(f'{pre_inter=}')

        post_inter = self.post_inter
        LOGGER.debug(f'{post_inter=}')

        limb = self._get_optional_limb()

        aim_vector = self.aim_vector

        LOGGER.setLevel(logging.INFO)  # TODO - Remove later /!\

        return create_asset_and_skin_proxy(name, pre_inter, post_inter, joints,
                                           aim_vector=aim_vector, limb=limb)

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
