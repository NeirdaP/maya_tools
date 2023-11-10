from smks_core.logging import LOGGER
from smks_core.utils.maya.bounding_boxes import get_max_bounding_size

from smks_core.utils.python.json_tools import write_file

from smks_core.pipe.path_tools import (get_task_guides_file_path,
                                       prepare_directory, )
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import \
    (ExistingGuidesError, NoGuidesError, )
from smks_core.utils.maya.decorators import undoable
from smks_core.utils.python.decorators import measure_elapsed_time
from smks_core.utils.python.json_tools import get_ordered_dict_from_file
from supa.lib.py_tools.features.pymonk.controller._abstract_pymonk_asset_controller import \
    _AbstractPymonkAssetController
from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning


class _AbstractPymonkGuidesController(_AbstractPymonkAssetController):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _get_guides_export_file_path(self, load=False):
        default_path = get_task_guides_file_path()
        if default_path is None:
            raise UserCancelledWarning('No path selected.')
        LOGGER.info(f'default_path: {default_path}')
        prepare_directory(default_path)
        return self.maya_controller.get_json_file_path(load, default_path)

    @undoable
    @notify_user
    def import_guides_placement(self):
        """
        Import guides placement
        """
        user_file_path = self._get_guides_export_file_path(load=True)
        LOGGER.info(f'user_file_path: {user_file_path}')
        guides_matrix_dict = get_ordered_dict_from_file(user_file_path)

        try:
            self.asset_controller.recursive_set_guides_matrix(
                self.root_limb_model, guides_matrix_dict)
        except NoGuidesError as e:
            raise NoGuidesError(f'{str(e)}.\nPlease build guides before '
                                f'importing a guides placement.')
        self.message('Guides placements have been successfully imported.')

    @undoable
    @notify_user
    def delete_target_limbs_guides(self):
        """
        Delete given limb's guide
        """
        self.model.limbs.target_limb_model.delete_guides()

    @undoable
    @notify_user
    def lock_selected_guides(self):
        """
        Lock selected guides
        """
        selected_guides = self.maya_controller.selected_guides
        LOGGER.info(f'Locking {len(selected_guides)} selected guides...')
        for guide in selected_guides:
            self.asset.guide_builder.lock_guide(guide)

    @undoable
    @notify_user
    def unlock_selected_guides(self):
        """
        Unlock selected guides
        """
        selected_guides = self.maya_controller.selected_guides
        selected_guide_locks = self.maya_controller.selected_guide_locks
        selected_guides.extend(self.maya_controller.get_guides_from_locks(
            selected_guide_locks))
        selected_guides = set(selected_guides)
        LOGGER.info(f'Unlocking {len(selected_guides)} selected guides...')
        for guide in selected_guides:
            self.asset.guide_builder.unlock_guide(guide)

    @measure_elapsed_time
    @undoable
    @notify_user
    def build_asset_guides(self):
        """
        Create or rebuild asset guides for every limb of the asset
        """
        self.maya_controller.close_node_editor()
        asset = self.asset
        self.progress_dialog.start_progress(asset, asset.depth)
        particle = ''
        try:
            asset.build_all_guides()
        except ExistingGuidesError as e:
            if self._get_user_confirm(f'{e}.\nWould you like to rebuild them?'):
                asset.delete_all_guides()
                asset.build_all_guides()
                particle = 're -'
            else:
                raise e
        finally:
            self.progress_dialog.end_progress(f'Asset Guides have been '
                                               f'successfully {particle}built.')
            # self.maya_controller.set_maya_to_guides_mode()

    @undoable
    def create_asset_and_guides(self):
        """
        Run a half actorize:
        - Ask for an asset name and then use it to create a new Pymonk Asset
        - Build Asset Guides

    Use it if you need:
        - to replace the fly guide
        - to adjust the guide controllers size
    (Don't forget to building the final rig when done)
        """
        selected_transforms = self.maya_controller.selected_transforms
        size = get_max_bounding_size(selected_transforms, recursive=True)
        self.maya_controller.select_items([])

        self.create_asset()
        # self.build_asset_guides()
        asset = self.asset
        asset.build_all_guides()

        for guide_jnt in asset.guide_joints:
            guide_jnt.radius.set(size)

        return asset

    @notify_user
    def actorize(self):
        """
        Run a complete actorize:
        - Ask for an asset name and then use it to create a new Pymonk Asset
        - Build Asset Guides
        - Build Asset Mod (has no effect on a simple actor)
        - Build the rig controllers for every limb of the asset
        """
        asset = self.create_asset_and_guides()
        asset.build_all_mod()
        asset.build_all_rig()
        asset.actorize_msh_grp()

    def export_guides_matrix(self):
        """
        Export guides position
        """
        user_file_path = self._get_guides_export_file_path(load=False)
        LOGGER.info(f'user_file_path: {user_file_path}')
        write_file(self.asset_controller.get_guides_matrix(), user_file_path)

    @undoable
    @notify_user
    def delete_asset_guides(self):
        """
        Delete all asset guides
        """
        self.asset.delete_all_guides()
        message = 'Delete asset guides complete'
        LOGGER.info(message)
        return message
