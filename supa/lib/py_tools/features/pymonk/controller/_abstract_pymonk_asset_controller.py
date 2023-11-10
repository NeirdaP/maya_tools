import pprint

from smks_core.logging import LOGGER

from smks_core.pipe.path_tools import (prepare_directory,
                                       get_task_asset_structure_file_path, )
from smks_core.rigging.pymonk.assets.maya_asset import MayaAsset
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.utils.maya.bounding_boxes import get_max_bounding_size
from smks_core.utils.maya.decorators import undoable
from smks_core.utils.python.dict_tools import count_key_occurrences
from smks_core.utils.python.json_tools import (get_ordered_dict_from_file,
                                               write_file)
from supa.lib.py_tools.features.pymonk.controller._abstract_pymonk_limbs_controller import \
    _AbstractPymonkLimbsController

from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import (
    ConfirmDialog)


class _AbstractPymonkAssetController(_AbstractPymonkLimbsController):
    _CHILDREN_KEY = PymonkEnum.CHILDREN_KEY

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _get_asset_structure_export_file_path(self, load=False):
        default_path = get_task_asset_structure_file_path()
        if default_path is None:
            raise UserCancelledWarning('No path selected.')
        LOGGER.info(f'default_path: {default_path}')
        prepare_directory(default_path)
        return self.maya_controller.get_json_file_path(load, default_path)

    @undoable
    @notify_user
    def create_asset(self):
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        return MayaAsset(model=None, name=self._get_user_name_input(),
                         naming_convention_name=self.ui_naming_convention_name)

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
    def import_asset_structure(self):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        user_file_path = self._get_asset_structure_export_file_path(load=True)
        asset_structure_dict = get_ordered_dict_from_file(user_file_path)
        self.progress_dialog.start_progress(self.asset, self.asset.depth)
        self.asset.apply_preset(asset_structure_dict)
        self.progress_dialog.end_progress('Asset Structure has been '
                                           'successfully applied.')

    def export_asset_structure(self):
        """
        Export asset structure
        """
        user_file_path = self._get_asset_structure_export_file_path(load=False)
        LOGGER.info(f'user_file_path: {user_file_path}')
        # write_file(self.asset_controller.get_asset_structure(extended=True),
        #            user_file_path)
        write_file(self.asset.get_structure_dict(config=True), user_file_path)

    def export_preset_from_asset_structure(self):
        """
        Export a new preset from current asset structure.
        """
        user_file_path = self._get_asset_structure_export_file_path(load=False)
        LOGGER.info(f'user_file_path: {user_file_path}')
        # write_file(self.asset_controller.get_asset_structure(extended=False),
        #            user_file_path)
        write_file(self.asset.get_structure_dict(config=False), user_file_path)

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

        # ask user confirmation for altering existing asset structure
        if self.root_limb_model.get_children():
            dialog = ConfirmDialog(
                'Root already has attached limbs that may be overwritten by new'
                'preset.\nDo you want to continue?')
            if not dialog.exec_():
                raise UserCancelledWarning()
            self.delete_asset_limbs()

        # apply preset
        asset_structure_dict = user_selected_asset_structure.dict
        asset = self.asset
        depth = count_key_occurrences(asset_structure_dict, self._CHILDREN_KEY)
        self.progress_dialog.start_progress(asset, depth)
        asset.apply_preset(asset_structure_dict)
        self.progress_dialog.end_progress('Preset has been successfully '
                                          'applied.')

    @undoable
    @notify_user
    def delete_asset_limbs(self, memory_locs=True):
        """
        Delete all children limbs of the root
        """
        self._get_user_confirm('You are about to delete all the limb from the '
                               'scene and loose the asset structure.\nYou '
                               'won\'t be able to generate guides or rig '
                               'controllers without creating a new asset.\nDo '
                               'you wish to continue?')
        asset = self.asset
        self.progress_dialog.start_progress(asset, asset.depth)
        asset.add_handler(self.progress_dialog.increment_progress)
        asset.delete_all_limbs(memory_locs=memory_locs)
        self.progress_dialog.end_progress('Asset Limbs have been '
                                           'successfully deleted.')

    def unactorize(self):
        """
        Remove all controllers, guides, mod and limbs that had previously
        been generated by the Pymonk for the scene's Asset (if any limbs are
        found).
        """
        asset = self.asset
        if not asset:
            self.message('No asset could be found in the scene.')
            return
        asset.unactorize_msh_grp()
        self.delete_asset_limbs(memory_locs=False)

    @undoable
    @notify_user
    def build_asset_mod(self):
        """
        Build the mod of every limb in the asset starting from the root.
        """
        self.maya_controller.close_node_editor()
        asset = self.asset
        self.progress_dialog.start_progress(asset, asset.depth)
        asset.build_all_mod()
        self.progress_dialog.end_progress('Asset Mod has been successfully '
                                           'built.')

    @undoable
    @notify_user
    def build_asset_rig(self):
        """
        Build the rig controllers for every limb of the asset
        (you need to create an asset and builds its guides first).
        """
        self.maya_controller.close_node_editor()
        asset = self.asset
        self.progress_dialog.start_progress(asset, asset.depth)
        asset.build_all_rig()
        self.progress_dialog.end_progress('Asset Rig has been successfully '
                                           'built.')

    def delete_asset_mod(self):
        """
        Delete the mod for every limb of the asset
        """
        asset = self.asset
        self.progress_dialog.start_progress(asset, asset.depth)
        asset.delete_all_mod()
        self.progress_dialog.end_progress('Asset Mod has been successfully '
                                           'deleted.')

    def delete_asset_rig(self):
        """
        Delete the rig for every limb of the asset
        """
        asset = self.asset
        self.progress_dialog.start_progress(asset, asset.depth)
        asset.delete_all_rig()
        self.progress_dialog.end_progress('Asset Rig has been successfully '
                                           'deleted.')

    def print_asset_structure(self):
        """
        Print asset structure dict
        """
        pprint.pprint(self.asset_controller.get_asset_structure())
