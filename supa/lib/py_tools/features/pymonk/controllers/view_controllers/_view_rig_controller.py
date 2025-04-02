from logging import Logger
from pathlib import Path

from smks_core.src.exceptions import NoAllSkinSetMembersError
from smks_core.src.logging import LOGGER
from smks_core.src.logging.report import Report
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.maya.facades.skinning_facade import SkinningFacade
from smks_core.src.maya.ui.dialogs import FileMode
from smks_core.src.pipe.config import DataTypesExtension
from smks_core.src.pipe.file_paths import get_incremented_file_path
from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.pymonk.core.directories import (
    get_anims_shape_data_directory)
from smks_core.src.pymonk.core.exceptions.builders import ExistingRigError
from smks_core.src.pymonk.core.exceptions.shapes import NoShapeDataError
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.anim_shape_data\
    import get_anims_shape_data
from smks_core.src.python.json_tools import write_json_file
from smks_core.src.python.time import measure_elapsed_time
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.dialogs.confirm_dialog import ConfirmDialog
from supa.lib.py_tools.features.actorize.actorize_dialog import ActorizeDialog
from supa.lib.py_tools.features.pymonk.controllers._decorators import (
    log_time_and_status)
from supa.lib.py_tools.features.pymonk.models.pymonk_editable_model import (
    PymonkEditableModel)
from supa.lib.py_tools.projects.config import get_asset_patch_function


class _PymonkViewRigController:
    """
    Concern: Provide a view related api to handle rig building, based on the
    model's data, while updating the progress dialog and printing reports
    """

    def __init__(self,
                 model: PymonkEditableModel,
                 view: ActorizeDialog,
                 report: Report,
                 logger: Logger):
        self._model = model
        self._view = view
        self._report = report
        self._logger = logger

        self._maya_view = MayaViewFacade()
        self._skinning = SkinningFacade()


    # region Private Properties
    @property
    def _progress_dialog(self):
        return self._view.progress_dialog
    # endregion

    # region Public Methods
    def set_animation_mode(self, asset: Asset):
        """
        Set asset's animation mode and display a message in Maya UI.
        """
        asset.set_animation_mode()
        self._maya_view.message('Animation mode')
        # self.maya_controller.set_maya_to_animation_mode()

    @measure_elapsed_time
    @log_time_and_status
    def backup_skin_weights(self):
        """
        Save skin weights from every geometry that is a member of the
        all_skin_set.
        """
        amount = len(self._skinning.all_skin_set_members)
        self._view.progress_dialog.start(self._skinning, amount)
        self._logger.debug(f'all_skin_set has: {amount} member geometries.')
        try:
            self._skinning.export_all_skin_set_members_skin_weights()
            self._logger.info('Successfully exported skin weights.')
        except NoAllSkinSetMembersError as e:
            self._logger.warning(str(e))

    def build_asset_rig(self, asset: Asset):
        """
        - Build the rig controllers for every limb of the asset
        - constrain the msh_grp to the fly anim controller (optional).
        (you need to create an asset and build its guides first).
        Args:
            asset: Pymonk MayaAsset instance.
        """
        # particle = 're -' if rebuild else ''
        self._maya_view.close_node_editor()
        # LOGGER.flush_log_file()

        self._view.progress_dialog.start(asset, asset.size)

        asset.build_all_rig(actorize_msh_grp=self._model.constraint_msh_grp)

        if self._model.auto_skin:
            self._restore_skin_weights()

        project_name = self._model.pipe.project_name
        self._run_asset_patch(project_name, asset)

        self.set_animation_mode(asset)

    @measure_elapsed_time
    @undoable
    def build_or_rebuild_asset_rig(self, asset):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        try:
            self.build_asset_rig(asset=asset)
        except ExistingRigError as e:
            if self._view.get_user_confirm(f'{e}\nWould you like to rebuild '
                                         f'them?'):
                self.backup_skin_weights()
                self._delete_asset_rig(asset)
                self.build_asset_rig(asset)
            else:
                self._report.print_final_report()
                raise e

    @measure_elapsed_time
    @show_error_dialog
    @log_time_and_status
    def delete_asset_rig(self, asset):
        """
        Delete the rig for every limb of the asset
        """
        dialog = ConfirmDialog('Do you really want to delete the entire rig?')
        if dialog.exec_():
            self._view.show_progress_dialog()
            self.backup_skin_weights()
            self._delete_asset_rig(asset)

    @show_error_dialog
    @log_time_and_status
    def export_anims_shape(self, asset, *args, **kwargs):
        """
        Export anim controllers shapes
        """
        self._progress_dialog.start(asset, asset.size)
        try:
            file_path = self._export_anims_shape(*args, **kwargs)
            self._logger.info(f'Anim shapes exported at: {file_path}')
        except Exception as e:
            self._logger.warning(str(e))
    # endregion

    # region Private Methods
    def _restore_skin_weights(self):
        """
        If a non-empty all_skin_set has geometry members, tries to import
        saves skin weights on them.
        """
        all_skin_set_members = self._skinning.all_skin_set_members
        if not all_skin_set_members:
            return

        amount = len(all_skin_set_members)
        self._view.progress_dialog.start(all_skin_set_members, amount)
        self._logger.info(f'Restoring skin weights on {amount} geometries.')
        try:
            self._skinning.import_skin_weight_on_items(all_skin_set_members)
        except Exception as e:
            self._logger.warning(str(e))
        finally:
            self._logger.info('Successfully restored skin weights.')

    def _run_asset_patch(self, project_name: str, asset: Asset) -> bool:
        """
        Args:
            project_name: project name str.
            asset: MayaAsset instance.

        Returns:
            True if a patch has been run, False otherwise.
        """
        self._view.progress_dialog.start(asset, 1)
        self._logger.info('Running asset patch')

        patch = get_asset_patch_function(project_name, asset.name)
        if patch:
            self._logger.info(f'Running asset patch function: {patch}')
            patch()
            self._view.progress_dialog.increment_progress()
            self._logger.info(f'Asset Patch has been successfully ran on '
                              f'asset: {asset.name}.')
            return True
        else:
            self._logger.warning(f'No Patch could be found from project_name: '
                             f'{project_name}, asset: {asset.name}.')
            return False

    @measure_elapsed_time
    def _delete_asset_rig(self, asset: Asset):
        """
        Delete the rig for every limb of the asset
        """
        self._view.progress_dialog.start(asset, asset.size)
        self._logger.info('Deleting asset rig')
        asset.delete_all_rig()
        self._logger.info('Asset Rig has been successfully deleted.')

    def _export_anims_shape(self, asset, auto: bool=False,
                           ext: str=DataTypesExtension.SHAPES) -> Path:
        """
        Export guide_joints shape data into a json file
        Args:
            auto: if set to True, define an incremented file_path and export
            the custom anim shapes as a json file to this location.
            ext: file extension

        Returns: None
        """
        directory = get_anims_shape_data_directory(asset.data_directory,
                                                   asset.task_name)
        if auto:
            file_path = get_incremented_file_path(directory, ext)
        else:
            file_path = self._maya_view.get_user_file_path(FileMode.ANY_FILE,
                                                           directory)
        LOGGER.info(f'file_path: {file_path}')

        # TODO - FIX
        shape_data = get_anims_shape_data(asset.root, recursive=True)

        if not shape_data:
            raise NoShapeDataError(f'No shape_data to write for {asset}. '
                                   'File writing aborted.')
        if write_json_file(shape_data, file_path):
            return file_path
    # endregion
