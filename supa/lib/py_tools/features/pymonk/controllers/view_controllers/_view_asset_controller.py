from logging import Logger
from typing import Optional

from smks_core.src.linguistics.english.morphology.plural import plural
from smks_core.src.logging import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.facades.maya_scene_facade import MayaSceneFacade
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.maya.ui.dialogs import FileMode
from smks_core.src.pipe.config import DataTypesExtension
from smks_core.src.pipe.file_paths import get_incremented_file_path
from smks_core.src.pymonk.api.facades.assets_facade import AssetsFacade
from smks_core.src.pymonk.api.limb_models import get_root_limb_models
from smks_core.src.pymonk.core.asset_structures.asset_structure import (
    AssetStructure)
from smks_core.src.pymonk.core.asset_structures.utils import (
    get_asset_structure_names, get_asset_structure_from_name)
from smks_core.src.pymonk.core.assets.asset import Asset

from smks_core.src.pymonk.core.exceptions.assets import (
    ExistingAssetStructureError)
from smks_core.src.pymonk.core.limbs.settings.tools import get_limb_settings
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs, get_dict)
from smks_core.src.pymonk.core.maya.maya_assets.maya_asset_tools import (
    create_maya_asset)
from smks_core.src.pymonk.core.maya.maya_limb_models.utils import \
    delete_root_limb_models

from smks_core.src.python.json_tools import (get_ordered_dict_from_file,
                                             write_json_file)
from smks_core.src.qt.utils import get_user_confirm

from supa.lib.py_tools.features.pymonk.controllers._decorators import (
    log_time_and_status)

from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.exceptions import NoAssetError
from supa.lib.py_tools.features.pymonk.views.utils import (
    get_asset_structure_from_user, get_asset_name)


class _PymonkViewAssetController:
    """
    Concern: ?
    """
    def __init__(self, model, view, logger: Logger):
        self._model = model
        self._view = view
        self._logger = logger

        self._maya_scene = MayaSceneFacade()

        self._assets_facade = AssetsFacade()
        self._maya_view = MayaViewFacade()

    @property
    def _progress_dialog(self):
        return self._view.progress_dialog

    @property
    def _asset(self):
        return self._assets_facade.asset

    # region Public Methods
    @undoable
    @show_error_dialog
    @log_time_and_status
    def create_asset(self):
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order models to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        self._view.show_progress_dialog()
        self._maya_scene.clear_selection()
        name = self._get_user_name_input()
        nc = self._model.ui_naming_convention_name
        return create_maya_asset(name=name, naming_convention_name=nc)

    @log_time_and_status
    def delete_asset(self):
        amount = get_root_limb_models(ignore_referenced=True)

        message = (
            f'You are about to delete all assets ({amount}) from the scene and'
            f' loose their asset structures.\nIf you continue, you won\'t '
            f'be able to generate guides or rig controllers without creating '
            'a new asset.\nDo you wish to continue?')
        if not get_user_confirm(message):
            cancel_message = 'Deletion cancelled by user.'
            LOGGER.warning(cancel_message)
            self._logger.warning(cancel_message)
            self._maya_view.message(cancel_message)
            return

        post_amount = delete_root_limb_models()
        self._logger.info(f'Deleted: {post_amount}/{amount} '
                          f'asset{plural(amount)}.')

    def get_initialized_asset(self) -> Asset:
        """
        Create asset and set its segments based on the create_fly property.
        Returns:
            MayaAsset instance
        """
        _asset = self.create_asset()
        asset = self.asset
        if not asset:
            raise NoAssetError(f'Expected an asset, got: {asset}')

        if not self._model.create_fly:
            asset.root.segments = 2

        if self._model.create_cog:
            asset.structure.add_child_limb(asset.root,
                                           get_limb_settings('cog'))
        return asset

    @undoable
    @show_error_dialog
    @log_time_and_status
    def rename_asset(self, asset):
        """
        Rename existing asset by setting a new name in the Root
        limb model's 'asset_name' attribute.
        """
        prefilled_name = self._get_prefilled_name()
        asset_name = self._get_user_name_input(prefilled_name)
        self._asset.name = asset_name
        self._logger.info(f'Asset Name is now: {asset_name}')

    @show_error_dialog
    def select_preset(self) -> AssetStructure:
        """
        ask user for a preset type (asset_structure)
        Returns:

        """
        items = get_asset_structure_names()
        asset_structure_name = get_asset_structure_from_user(items,
                                                             parent=self._view)
        if asset_structure_name is None:
            raise RuntimeError('Unable to get user\'s asset structure choice.')
        return get_asset_structure_from_name(asset_structure_name)

    @undoable
    @show_error_dialog
    @log_time_and_status
    def apply_asset_structure(self, asset_structure: AssetStructure):
        self._logger.info(f'Preset name: {asset_structure.get_name()}')
        asset = self._asset
        self._progress_dialog.start(asset.root.progress, asset_structure.depth)
        asset.apply_preset(asset_structure)

    @undoable
    def select_and_apply_preset(self):
        """
        Apply an asset preset like biped, quadruped insect or arachnid to the
        current asset.
        """
        asset_structure = self.select_preset()

        # ask user confirmation for altering existing asset structure
        children = get_children_limbs(self._asset.root)
        if children:
            message = ('Root already has attached limbs that may be '
                       'overwritten by new preset.\nDo you want to continue?')
            user_confirm = get_user_confirm(message)
            if user_confirm:
                self.delete_asset_limbs()
            else:
                raise UserCancelledWarning()
        self.apply_asset_structure(asset_structure)

    def get_asset_structure_file_path(self, auto: bool=False,
                                      ext=DataTypesExtension.ASSET_STRUCTURE):
        directory = self.asset_structure_data_directory
        if auto:
            return get_incremented_file_path(directory, ext)
        else:
            return self.maya_controller.get_user_file_path(FileMode.ANY_FILE,
                                                           directory)

    @show_error_dialog
    @log_time_and_status
    def export_asset_structure(self, asset, auto=False,
                               ext=DataTypesExtension.ASSET_STRUCTURE):
        """Export asset structure"""
        self._progress_dialog.start(asset, asset.size)
        file_path = self.get_asset_structure_file_path(auto=auto)
        data = get_dict(asset.root, config=True)
        if write_json_file(data, file_path):
            self._logger.info(f'Exported asset_structure at: {file_path}')
            return file_path

    @undoable
    @show_error_dialog
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        """
        self._mirror_asset_limbs(asset=self._asset)

    @undoable
    def delete_asset_limbs(self):
        """
        Delete all children limbs of the root
        """
        self._delete_asset_limbs(asset=self._asset)

    @undoable
    @show_error_dialog
    def import_asset_structure(self, asset):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        asset_structure_dict = self._get_asset_structure_dict_from_user()
        self._progress_dialog.start(asset, asset.size)
        self._logger.info('Applying asset structure')
        try:
            asset.apply_preset(asset_structure_dict)
            self._logger.info('Asset Structure has been successfully applied.')
        except ExistingAssetStructureError as e:
            self._logger.error(str(e))
            raise e

    def set_limbs_mode(self, asset: Asset):
        """Set limb mode."""
        asset.set_limbs_mode()
        self._maya_view.message('Limbs mode')
        # self.maya_controller.set_maya_to_limbs_mode()
    # endregion

    # region Private Methods
    def _get_prefilled_name(self, asset: Optional[Asset]=None):
        prefilled_name = ''
        try:
            asset_name = asset.name
        except Exception as e:
            LOGGER.warning(str(e))
            asset_name = None

        if asset_name is None:
            try:
                prefilled_name = self._model.pipe.asset_name
            except Exception as e:
                LOGGER.warning(str(e))
        return prefilled_name

    def _get_user_name_input(self, pre_filled_name=None) -> str:
        """
        Returns:
            character name from the scene, and query it from user if None
        """
        return get_asset_name(pre_filled_name, parent=self._view)

    def _get_asset_structure_dict_from_user(self) -> AssetStructure:
        """
        Get the asset structure data file path from pipe controller.
        Ask user to specify the file path from this location.
        Returns:
            New AssetStructure with the content of a json file as dict.
        """
        user_file_path = self._maya_view.get_user_file_path(
                FileMode.SINGLE_EXISTING_FILE,
                self.asset_structure_data_directory)
        asset_structure = AssetStructure()
        asset_structure.dict = get_ordered_dict_from_file(user_file_path)
        return asset_structure

    @undoable
    @show_error_dialog
    @log_time_and_status
    def _mirror_asset_limbs(self, asset):
        """
        Mirror all sided limbs that should be mirrored
        """
        self._maya_view.close_node_editor()
        self._progress_dialog.start(asset, asset.size)
        asset.mirror_all_limbs()
    # endregion
