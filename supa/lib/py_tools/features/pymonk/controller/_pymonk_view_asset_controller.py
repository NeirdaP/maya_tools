from smks_core.logging import LOGGER

from smks_core.maya.decorators import undoable
from smks_core.pymonk.assets.asset_structures.asset_structure import (
    AssetStructure)
from smks_core.pymonk.assets.asset_structures.tools import (
    get_asset_structure_names, get_asset_structure_from_name)
from smks_core.pymonk.assets.maya.maya_asset import MayaAsset
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import ExistingAssetStructureError
from smks_core.python.dicts import count_key_occurrences
from smks_core.python.json_tools import get_ordered_dict_from_file
from supa.lib.py_tools.features.pymonk.controller.decorators import (
    log_time_and_status)
from supa.lib.py_tools.features.pymonk.view.context_menus.\
    selection_context_menu import SelectContextMenu
from supa.lib.py_tools.features.pymonk.view.tools import get_user_confirm

from supa.lib.py_tools.qt.decorators import show_error_dialog
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.controller.\
    _pymonk_view_properties_controller import _PymonkViewPropertiesControllers


class _PymonkViewAssetController(_PymonkViewPropertiesControllers):
    def __init__(self, model, view):
        super().__init__(model, view)

    def _get_user_name_input(self):
        """
        Get character name from the scene, and query it from user if None
        :return: existing or asset_name
        :rtype: str
        """
        try:
            asset_name = self.asset_name
        except Exception as e:
            LOGGER.warning(str(e))
            asset_name = None
            pass

        pre_filled_name = ''
        if asset_name:
            pre_filled_name = asset_name
        else:
            try:
                pre_filled_name = self.pipe_controller.asset_name
            except Exception as e:
                LOGGER.warning(str(e))
        return self.view_controller.get_asset_name(pre_filled_name)

    @log_time_and_status
    def _create_asset(self) -> MayaAsset:
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order models to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        self.show_progress_dialog()
        self.maya_controller.select_items([])
        name = self._get_user_name_input()
        asset = MayaAsset(model=None, name=name,
                         naming_convention_name=self.ui_naming_convention_name)
        # self.log.info(f'Created asset: {name}')
        return asset

    def _get_asset_structure_dict_from_user(self) -> dict:
        """
        Get the asset structure data file path from pipe controller.
        Ask user to specify the file path from this location.
        Return the content of the selected json file as a dict.
        Returns:

        """
        directory = self.pipe_controller.get_asset_structure_data_file_path()
        user_file_path = self.maya_controller.get_user_file_path(True,
                                                                 directory)
        asset_structure_dict = get_ordered_dict_from_file(user_file_path)
        return asset_structure_dict

    @undoable
    @show_error_dialog
    def _import_asset_structure(self, asset):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        asset_structure_dict = self._get_asset_structure_dict_from_user()
        self.progress_dialog.start(asset, asset.size)
        self.log.info('Applying asset structure')
        try:
            asset.apply_preset(asset_structure_dict)
            self.log.info('Asset Structure has been successfully applied.')
        except ExistingAssetStructureError as e:
            self.log.error(str(e))
            raise e

    @undoable
    @show_error_dialog
    @log_time_and_status
    def _mirror_asset_limbs(self, asset):
        """
        Mirror all sided limbs that should be mirrored
        """
        self.maya_controller.close_node_editor()
        self.progress_dialog.start(asset, asset.size)
        asset.mirror_all_limbs()

    @undoable
    @show_error_dialog
    @log_time_and_status
    def _delete_asset_limbs(self, asset):
        """
        Delete all children limbs of the root
        """
        message = (
            'You are about to delete all limbs from the scene and loose the '
            'asset structure.\nYou won\'t be able to generate guides or rig '
            'controllers without creating a new asset.\nDo you wish to '
            'continue?')
        if not get_user_confirm(message):
            cancel_message = 'Deletion cancelled by user.'
            LOGGER.warning(cancel_message)
            self.log.warning(cancel_message)
            self.message(cancel_message)
            return

        self.show_progress_dialog()

        self.progress_dialog.start(asset, asset.size * 4)
        LOGGER.info(f'self.protected_groups: {self.protected_groups}')
        asset.delete_all_limbs(memory_locs=self.memory_locs,
                               protected_groups=self.protected_groups)
        self._root_limb_models = []

    @undoable
    @show_error_dialog
    def create_asset(self) -> MayaAsset:
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order models to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        return self._create_asset()

    @undoable
    @show_error_dialog
    @log_time_and_status
    def rename_asset(self):
        """
        Rename existing asset by setting a new name in the Root
        limb model's 'asset_name' attribute.
        """
        asset_name = self._get_user_name_input()
        self.asset.name = asset_name
        self.log.info(f'Asset Name is now: {asset_name}')

    def _get_asset_structure_from_user(self) -> AssetStructure:
        """
        Ask user to select an asset_structure
        Returns:
            Selected asset_structure
        """
        menu = SelectContextMenu(get_asset_structure_names(),
                                 color=PymonkEnum.YELLOW)
        menu.set_controller(self)
        name = self.view.place_and_open_context_menu(menu)
        return get_asset_structure_from_name(name)

    @show_error_dialog
    def select_preset(self) -> AssetStructure:
        """
        ask user for a preset type (asset_structure)
        Returns:

        """
        user_selected_asset_structure = self._get_asset_structure_from_user()
        if user_selected_asset_structure is None:
            raise RuntimeError('Unable to get user\'s asset structure choice.')
        return user_selected_asset_structure

    @undoable
    @show_error_dialog
    @log_time_and_status
    def apply_asset_structure(self, asset_structure: AssetStructure):
        self.log.info(f'Preset name: {asset_structure.get_name()}')
        asset_structure_dict = asset_structure.dict
        asset = self.asset
        depth = count_key_occurrences(asset_structure_dict, self._CHILDREN_KEY)
        self.progress_dialog.start(asset, depth)
        asset.apply_preset(asset_structure_dict)

    @undoable
    def select_and_apply_preset(self):
        """
        Apply an asset preset like biped, quadruped insect or arachnid to the
        current asset.
        """
        asset_structure = self.select_preset()

        # ask user confirmation for altering existing asset structure
        if self.root_limb_model.get_children():
            message = ('Root already has attached limbs that may be '
                       'overwritten by new preset.\nDo you want to continue?')
            user_confirm = get_user_confirm(message)
            if user_confirm:
                self.delete_asset_limbs()
            else:
                raise UserCancelledWarning()
        self.apply_asset_structure(asset_structure)

    def import_asset_structure(self):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        self._import_asset_structure(asset=self.asset)

    @undoable
    @show_error_dialog
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        """
        self._mirror_asset_limbs(asset=self.asset)

    @undoable
    def delete_asset_limbs(self):
        """
        Delete all children limbs of the root
        """
        self._delete_asset_limbs(asset=self.asset)
