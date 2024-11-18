from smks_core.logging import LOGGER

from smks_core.maya.decorators import undoable
from smks_core.maya.selection.pymel import select_items
from smks_core.pymonk.assets.maya.maya_asset import MayaAsset
from smks_core.pymonk.exceptions import (ExistingAssetStructureError,
                                         ParentingError)
from smks_core.python.dicts import count_key_occurrences
from smks_core.python.json_tools import get_ordered_dict_from_file

from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.controller.\
    _pymonk_view_properties_controller import _PymonkViewPropertiesControllers
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import (
    ConfirmDialog)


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

    def _create_asset(self) -> MayaAsset:
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        self.show_progress_dialog('_create_asset')
        self.log.info('Creating asset')
        select_items([])
        name = self._get_user_name_input()
        asset = MayaAsset(model=None, name=name,
                         naming_convention_name=self.ui_naming_convention_name)
        self.log.info(f'Created asset: {name}')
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
    @notify_user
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
    @notify_user
    def _mirror_asset_limbs(self, asset):
        """
        Mirror all sided limbs that should be mirrored
        """
        self.maya_controller.close_node_editor()
        self.progress_dialog.setWindowTitle('_mirror_asset_limbs')
        self.progress_dialog.start(asset, asset.size)
        self.log.info('Mirroring asset limbs')
        asset.mirror_all_limbs()
        self.log.info('Asset Limbs have been successfully mirrored.')

    @undoable
    @notify_user
    def _delete_asset_limbs(self, asset):
        """
        Delete all children limbs of the root
        """
        if not self._get_user_confirm('You are about to delete all limbs from '
                                      'the scene and loose the asset '
                                      'structure.\n'
                                      'You won\'t be able to generate guides '
                                      'or rig controllers without creating a '
                                      'new asset.\n'
                                      'Do you wish to continue?'):
            LOGGER.info('Deletion cancelled by user.')
            self.message('Deletion cancelled by user.')
            return

        self.progress_dialog.start(asset, asset.size * 4)
        self.log.info('Deleting asset limbs')
        LOGGER.info(f'self.memory_locs: {self.memory_locs}')
        LOGGER.info(f'self.protected_groups: {self.protected_groups}')
        asset.delete_all_limbs(memory_locs=self.memory_locs,
                               protected_groups=self.protected_groups)
        self._root_limb_models = []
        self.log.info('Asset Limbs have been successfully deleted.')

    @undoable
    @notify_user
    def create_asset(self) -> MayaAsset:
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        return self._create_asset()

    @undoable
    @notify_user
    def rename_asset(self):
        """
        Rename existing asset by setting a new name in the
        'asset_name' attribute of the 'root' LimbLoc instance in the scene.
        """
        # self.asset_controller.asset_name = self._get_user_name_input()
        self.asset.name = self._get_user_name_input()

    @undoable
    @notify_user
    def select_and_apply_preset(self):
        """
        Apply an asset preset like biped, quadruped insect or arachnid to the
        current asset.
        """
        # ask user for a preset type (asset_structure)
        user_selected_asset_structure = self._get_user_asset_structure()
        if user_selected_asset_structure is None:
            raise RuntimeError('Unable to get user\'s asset structure choice.')

        preset_name = user_selected_asset_structure.__name__
        self.show_progress_dialog('select_and_apply_preset')
        # ask user confirmation for altering existing asset structure
        if self.root_limb_model.get_children():
            message = ('Root already has attached limbs that may be '
                       'overwritten by new preset.\nDo you want to continue?')
            dialog = ConfirmDialog(message)
            if not dialog.exec_():
                e = UserCancelledWarning()
                self.log.error(str(e))
                raise e
            self.delete_asset_limbs()

        # apply preset
        asset_structure_dict = user_selected_asset_structure.dict
        asset = self.asset
        depth = count_key_occurrences(asset_structure_dict, self._CHILDREN_KEY)
        self.progress_dialog.start(asset, depth)
        self.log.info(f'Applying preset: {preset_name}')
        asset.apply_preset(asset_structure_dict)
        self.log.info(f'Successfully applied preset: {preset_name}.')

    def import_asset_structure(self):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        self._import_asset_structure(asset=self.asset)

    @undoable
    @notify_user
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        """
        self._mirror_asset_limbs(asset=self.asset)

    @undoable
    @notify_user
    def delete_asset_limbs(self):
        """
        Delete all children limbs of the root
        """
        self.show_progress_dialog('delete_asset_limbs')
        self._delete_asset_limbs(asset=self.asset)
