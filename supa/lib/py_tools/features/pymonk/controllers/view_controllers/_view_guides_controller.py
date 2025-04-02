from logging import Logger
from pathlib import Path
from typing import List

from smks_core.src.exceptions import SelectionError
from smks_core.src.logging import LOGGER
from smks_core.src.logging.report import Report
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.facades.maya_scene_facade import MayaSceneFacade
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.maya.ui.dialogs import FileMode
from smks_core.src.pipe.config import DataTypesExtension
from smks_core.src.pipe.file_paths import get_incremented_file_path
from smks_core.src.pymonk.api.facades.pymonk_facade import PymonkFacade

from smks_core.src.pymonk.core.directories import (
    get_guide_joints_shape_data_directory)
from smks_core.src.pymonk.core.exceptions.limbs.guides import (
    ExistingGuidesError, NoGuidesError)
from smks_core.src.pymonk.core.exceptions.shapes import NoShapeDataError
from smks_core.src.pymonk.core.maya.limb_guide_tools import delete_limb_guides
from smks_core.src.pymonk.core.maya.limb_part_tools.guide_joints.\
    guide_joint_shapes import (get_guide_joints_shape_data)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_locks import (
    lock_guides, unlock_guides)
from smks_core.src.pymonk.core.maya.limb_part_tools.limb_build_tools import (
    build_all_guides_and_set_dimensions, import_guides_placement_from_file)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.python.json_tools import (get_ordered_dict_from_file,
                                             write_json_file)
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.dialogs.confirm_dialog import ConfirmDialog
from smks_core.src.qt.utils import get_user_confirm
from supa.lib.py_tools.features.actorize.actorize_dialog import ActorizeDialog
from supa.lib.py_tools.features.pymonk.controllers._decorators import (
    log_time_and_status)


class _PymonkViewGuidesController:
    """
    Concern: Provide a view related api to handle guides
    """

    def __init__(self,
                 model,
                 view: ActorizeDialog,
                 report: Report,
                 logger: Logger):
        self._model = model
        self._view = view
        self._report = report
        self._logger = logger

        self._pymonk_facade = PymonkFacade()
        self._maya_scene = MayaSceneFacade()
        self._maya_view = MayaViewFacade()

        # not appropriate in a facade since it requires to pass the view
        # self._progress_dialog = ProgressOverviewDialog('Pymonk Log', view)

    # region Properties
    @property
    def _progress_dialog(self):
        return self._view.progress_dialog
    # endregion

    # region Public Methods
    @show_error_dialog
    def build_all_guides(self, asset, height, size):
        build_all_guides_and_set_dimensions(asset, height, size)

    @show_error_dialog
    def delete_asset_guides(self, asset):
        """
        Delete asset guides for every limb of the asset.
        """
        dialog = ConfirmDialog('Do you really want to delete all the guides?')
        if dialog.exec_():
            self._delete_asset_guides(asset)

    @undoable
    @log_time_and_status
    def import_latest_guides_placement(self, asset, selection=None):
        """
        Import guides placement from the latest file
        """
        file_path = self._pymonk_facade.get_guides_matrix_data_file_path()
        self._logger.info(f'file_path: {file_path}')
        import_guides_placement_from_file(asset, file_path,
                                          selection=selection)
        self._maya_view.message('Guides placements have been successfully '
                                'imported.')

    @undoable
    @show_error_dialog
    @log_time_and_status
    def build_or_rebuild_asset_guides(self, asset):
        """
        Create or rebuild asset guides for every limb of the asset.
        """
        try:
            self._progress_dialog.start(asset, asset.size)
            self._build_asset_guides(asset=asset)
            self._logger.info(f'Asset Guides have been successfully built.')
        except ExistingGuidesError as e:
            self._logger.warning(str(e))
            self._progress_dialog.start(asset, asset.size)
            self._logger.info(f'Asking user for a rebuild.')
            rebuild = get_user_confirm(f'{e}\nWould you like to rebuild them?')
            if rebuild:
                self._progress_dialog.start(asset, asset.size * 2)
                self._delete_asset_guides(asset=asset)
                self._build_asset_guides(asset=asset)
            else:
                self._logger.warning('Asset guides re-building interrupted.')
                raise e

    @undoable
    @show_error_dialog
    def create_or_rebuild_guides_on_limbs(self, limbs: List[MayaLimb]):
        """
        Create given limb's guide
        """
        for limb in limbs:
            try:
                limb.build_guides(recursive=False)
            except ExistingGuidesError as e:
                # If an ExistingGuidesError occurs, ask user if rebuild is
                # wanted
                dialog = ConfirmDialog(
                        f'{e}.\nWould you like to rebuild them?')
                if dialog.exec_():
                    # If yes, delete guides then run create function
                    # limb.delete_guides(recursive=False)
                    delete_limb_guides(limb)  # only on a specific limb

                    # limb.build_guides(recursive=False)
                    build_limb_guides(limb)  # to implement?
                else:
                    # Otherwise, raise the error
                    raise e

    @show_error_dialog
    def import_guides_placement(self):
        """
        Import Guides Placement
        """
        directory = self._pymonk_facade.get_guides_matrix_data_file_path()
        user_file_path = self._pymonk_facade.get_user_file_path(directory)
        self._logger.info(f'user_file_path: {user_file_path}')
        try:
            selection = self._maya_scene.selected_transforms
        except SelectionError as e:
            selection = None
        import_guides_placement_from_file(user_file_path, selection=selection)

    @undoable
    @show_error_dialog
    def lock_guides(self, guide_names: List[str], guide_locks_grp):
        """
        Lock Selected Guides
        """
        lock_guides(guide_names, guide_locks_grp)

    @undoable
    @show_error_dialog
    def unlock_guides(self, guides):
        """
        Unlock selected guides
        """
        LOGGER.info(f'Unlocking {len(guides)} guides...')
        # for guide in selected_guides:
        #     self.asset.guide_builder.unlock_guide(guide)  # TODO - FIX
        unlock_guides(guides)

    @show_error_dialog
    @log_time_and_status
    def export_guides_matrix(self, asset, *args, **kwargs):
        """
        Export Guides Placement
        """
        self._progress_dialog.start(asset, asset.size)
        file_path = super().export_guides_matrix(*args, **kwargs)
        self._logger.info(f'Guides matrix exported at: {file_path}')

    @show_error_dialog
    def export_guide_joints_shape(self, asset):
        """
        Export Guide Joints Shape
        """
        self._progress_dialog.start(asset, asset.size)
        self._logger.info('Exporting guide joints shape')
        try:
            file_path = self._export_guide_joints_shape(asset, auto, ext)
            self._logger.info(f'Guide joints shape exported at: {file_path}')
        except Exception as e:
            self._logger.warning(str(e))

    @show_error_dialog
    def import_anims_shape(self, *args, **kwargs):
        """
        Import anim controllers shapes
        """
        self._import_anims_shape(*args, **kwargs)

    @show_error_dialog
    def import_guide_joints_shape(self, *args, **kwargs):
        """
        Import Guide Joints Shape
        """
        super().import_guide_joints_shape(*args, **kwargs)

    def set_guides_mode(self, asset):
        """Set asset's guides mode and display a message in Maya UI."""
        asset.set_guides_mode()
        self._maya_view.message('Guides mode')
        # self.maya_controller.set_maya_to_guides_mode()
    # endregion

    # region Private Methods
    @undoable
    @log_time_and_status
    def _build_asset_guides(self, asset):
        """
        Create asset guides for every limb of the asset.
        """
        self._maya_view.close_node_editor()
        self._progress_dialog.start(asset, asset.size)
        asset.build_all_guides()
        self.import_latest_guides_placement()

    @undoable
    @log_time_and_status
    def _delete_asset_guides(self, asset, auto_backup=True):
        """
        Delete asset guides for every limb of the asset. If auto_backup is
        set to True, the asset structure and the guide matrices are first
        automatically exported as new incremented json files.
        """
        if auto_backup:
            self.export_asset_structure(asset, auto=True)
            self.export_guides_matrix(asset, auto=True)
            self.export_anims_shape(auto=True)
        self._maya_view.close_node_editor()
        self._progress_dialog.start(asset, asset.size)
        asset.delete_all_guides()

    @undoable
    def _import_anims_shape(self, asset):
        """
        Import shape data from a json file.
        """
        path = self._maya_view.get_user_file_path(
                self.anim_shape_data_directory)
        LOGGER.info(f'path: {path}')
        shape_data_dict = get_ordered_dict_from_file(path)

        try:
            asset.set_anims_shape_data(shape_data_dict, recursive=True)
            # TODO - FIX
        except NoGuidesError as e:
            raise NoGuidesError(
                f'{str(e)}.\nPlease build all guides before '
                f'importing guide joints shape data.')
        self._maya_view.message('Guides joints shapes have been successfully '
                                'updated.')

    def _export_guide_joints_shape(self, asset, auto: bool=False,
                                  ext: str=DataTypesExtension.SHAPES) -> Path:
        """
        Export guide_joints shape data into a json file
        Args:
            auto: if set to True, define an incremented file_path and export
            the custom anim shapes as a json file to this location.
            ext: file extension

        Returns: None
        """
        directory = get_guide_joints_shape_data_directory(asset.data_directory,
                                                          asset.task_name)
        if self._model.auto:
            file_path = get_incremented_file_path(
                    self.guide_joints_shape_data_directory, ext)
        else:
            file_path = self._maya_view.get_user_file_path(FileMode.ANY_FILE,
                                                           directory)
        LOGGER.info(f'file_path: {file_path}')

        shape_data = get_guide_joints_shape_data(asset.root, recursive=True)
        if not shape_data:
            raise NoShapeDataError(f'No shape_data to write for {asset}. File '
                                   f'writing aborted.')
        if write_json_file(shape_data, file_path):
            return file_path
    # endregion
