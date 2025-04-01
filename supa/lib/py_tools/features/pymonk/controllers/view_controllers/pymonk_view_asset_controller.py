from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.ui.dialogs import FileMode
from smks_core.src.pymonk.api.facades.assets_facade import AssetsFacade
from smks_core.src.pymonk.core.asset_structures.asset_structure import (
    AssetStructure)
from smks_core.src.pymonk.core.asset_structures.utils import (
    get_asset_structure_names, get_asset_structure_from_name)

from smks_core.src.pymonk.core.exceptions.assets import (
    ExistingAssetStructureError)
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs)

from smks_core.src.python.json_tools import get_ordered_dict_from_file
from smks_core.src.qt.utils import get_user_confirm

from supa.lib.py_tools.features.pymonk.controllers._decorators import (
    log_time_and_status)

from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.controllers.view_controllers.logger\
    import PymonkLogger
from supa.lib.py_tools.features.pymonk.views.utils import (
    get_asset_structure_from_user)


class PymonkViewAssetController:
    """
    Concern: ?
    """
    def __init__(self, view, logger: PymonkLogger):
        self._view = view
        self._assets_facade = AssetsFacade()
        self._logging = logger
        # self._logging.set_dialog(view.progress_dialog)  # Done in Main Ctrl

    @property
    def _log(self):
        return self._logging.log

    @property
    def _progress_dialog(self):
        return self._view.progress_dialog

    @property
    def _asset(self):
        return self._assets_facade.asset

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
    def import_asset_structure(self, asset):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        asset_structure_dict = self._get_asset_structure_dict_from_user()
        self._progress_dialog.start(asset, asset.size)
        self._log.info('Applying asset structure')
        try:
            asset.apply_preset(asset_structure_dict)
            self._log.info('Asset Structure has been successfully applied.')
        except ExistingAssetStructureError as e:
            self._log.error(str(e))
            raise e

    @undoable
    @show_error_dialog
    @log_time_and_status
    def _mirror_asset_limbs(self, asset):
        """
        Mirror all sided limbs that should be mirrored
        """
        self.close_node_editor()
        self._progress_dialog.start(asset, asset.size)
        asset.mirror_all_limbs()

    @undoable
    @show_error_dialog
    @log_time_and_status
    def rename_asset(self):
        """
        Rename existing asset by setting a new name in the Root
        limb model's 'asset_name' attribute.
        """
        asset_name = self._get_user_name_input()
        self._asset.name = asset_name
        self._log.info(f'Asset Name is now: {asset_name}')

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
        self._log.info(f'Preset name: {asset_structure.get_name()}')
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
