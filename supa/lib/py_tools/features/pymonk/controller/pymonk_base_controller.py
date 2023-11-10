import warnings
import pprint

from smks_core.logging import LOGGER

from smks_core.pipe.path_tools import (get_task_asset_structure_file_path,
                                       prepare_directory,
                                       get_task_guides_file_path)
from smks_core.rigging.pymonk.assets.maya_asset import MayaAsset
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.utils.maya.bounding_boxes import get_dimensions
from smks_core.utils.python.decorators import measure_elapsed_time
from smks_core.utils.python.dict_tools import count_key_occurrences

from smks_core.utils.python.json_tools import write_file
from smks_core.utils.python.json_tools import get_ordered_dict_from_file

from smks_core.utils.maya.decorators import undoable

from smks_core.shared_controllers.naming_convention_controller import (
    NamingConventionController)

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_updater \
    import PymelLimbUpdater
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs. \
    pymel_limb_exceptions import (ExistingGuidesError,  NoGuidesError,
                                  ParentingError)

from supa.lib.py_tools.features.pymonk.controller.\
    _abstract_pymonk_user_controller import AbstractPymonkUserController
from supa.lib.py_tools.features.pymonk.controller._view_controller import (
    ViewController)
from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import (
    ConfirmDialog)
from supa.lib.py_tools.features.pymonk.view.dialogs.progress_dialog import (
    ProgressDialog)


warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PymonkBaseController(AbstractPymonkUserController):
    """
    Class that
    """
    _CHILDREN_KEY = PymonkEnum.CHILDREN_KEY

    @staticmethod
    def _get_user_confirm(message):
        """
        Display a confirm dialog including the given text message.
        :param message:
        :type message:
        :return: user choice
        :rtype: int
        """
        assert isinstance(message, str), f'Expected a message of type str, ' \
                                         f'got: {type(message)}'
        dialog = ConfirmDialog(message)
        return dialog.exec_()

    def __init__(self, model, view):
        super().__init__()

        self._naming_convention_controller = NamingConventionController(model)
        self._view_controller = ViewController(view)
        self._progress_dialog = ProgressDialog(self.view)

    @property
    def model(self):
        return self.naming_convention_controller.model

    @property
    def naming_convention_controller(self):
        return self._naming_convention_controller

    @property
    def view_controller(self):
        return self._view_controller

    @property
    def progress_dialog(self):
        return self._progress_dialog

    @property
    def ui_naming_convention_name(self):
        return self.naming_convention_controller.ui_naming_convention_name

    @property
    def ui_side(self):
        return self.naming_convention_controller.ui_side

    @property
    def view(self):
        return self.view_controller.view

    def _get_asset_structure_export_file_path(self, load=False):
        default_path = get_task_asset_structure_file_path()
        if default_path is None:
            raise UserCancelledWarning('No path selected.')
        LOGGER.info(f'default_path: {default_path}')
        prepare_directory(default_path)
        return self.maya_controller.get_json_file_path(load, default_path)

    def _get_guides_export_file_path(self, load=False):
        default_path = get_task_guides_file_path()
        if default_path is None:
            raise UserCancelledWarning('No path selected.')
        LOGGER.info(f'default_path: {default_path}')
        prepare_directory(default_path)
        return self.maya_controller.get_json_file_path(load, default_path)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def set_controller(self):
        self.view.set_controller(self)

    def show_view(self):
        self.view_controller.show_view()

    def message(self, message):
        """
        Display given message in the Maya viewport
        :param message: text message to display
        :type message: str
        """
        self.maya_controller.display_hud_message(message)

    @notify_user
    def actorize(self):
        """
        Run a complete actorize:
        - Ask for an asset name and then use it to create a new Pymonk Asset
        - Build Asset Guides
        - Build Asset Mod (has no effect on a simple actor)
        - Build the rig controllers for every limb of the asset
        """

        size = max(get_dimensions(self.maya_controller.selected_deformables))

        self.maya_controller.select_items([])

        self.create_asset()

        asset = self.asset
        asset.build_all_guides()

        for guide_jnt in asset.guide_joints:
            guide_jnt.radius.set(size)
        # asset.build_all_mod()
        # asset.build_all_rig()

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
        self.delete_asset_limbs()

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

    def export_guides_matrix(self):
        """
        Export guides position
        """
        user_file_path = self._get_guides_export_file_path(load=False)
        LOGGER.info(f'user_file_path: {user_file_path}')
        write_file(self.asset_controller.get_guides_matrix(), user_file_path)

    def print_asset_structure(self):
        """
        Print asset structure dict
        """
        pprint.pprint(self.asset_controller.get_asset_structure())

    def print_guides_matrix_dict(self):
        """
        Print guides matrix dict
        """
        pprint.pprint(self.asset_controller.get_guides_matrix())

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

    def set_follower_limbs(self):
        """
        Set each selected limb as a follower of the last limb selected.
        """
        selected_limb_models = self.model.limbs.get_selected_limb_models()
        if len(selected_limb_models) < 2:
            raise ParentingError(f'Expected at least two limbs selected to '
                                 f'perform set_follower, '
                                 f'got {selected_limb_models}.')
        leader = selected_limb_models[-1]
        followers = selected_limb_models[:-1]
        for follower in followers:
            leader.add_follower(follower)

    @undoable
    @notify_user
    def mirror_limb(self):
        for limb in self.target_limbs:
            self.asset.mirror(limb, mirror_vector=(-1, 1, 1), recursive=False)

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
    def delete_asset_guides(self):
        """
        Delete all asset guides
        """
        # self.asset_controller.recursive_delete_limb_guides(self.root_limb_model)
        self.asset.delete_all_guides()
        message = 'Delete asset guides complete'
        LOGGER.info(message)
        return message

    @undoable
    @notify_user
    def reparent_limb(self, limb, parent_limb):
        """
        parent given limb to new given parent_limb
        :param limb: limb to parent
        :type limb: PymelLimb
        :param parent_limb: new parent of limb
        :type parent_limb: PymelLimb
        """
        limb.set_parent(parent_limb)
        # self.asset_controller.parent_limb(limb, parent_limb)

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
            self.maya_controller.set_maya_to_guides_mode()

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
        self.create_asset()
        self.build_asset_guides()

    @undoable
    @notify_user
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        """
        self.maya_controller.close_node_editor()
        asset = self.asset
        self.progress_dialog.start_progress(asset, asset.depth)
        self.asset.mirror_all_limbs()
        self.progress_dialog.end_progress('Asset Limbs have been successfully '
                                           'mirrored.')

    @undoable
    @notify_user
    def delete_asset_limbs(self):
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
        asset.delete_all_limbs()
        self.progress_dialog.end_progress('Asset Limbs have been '
                                           'successfully deleted.')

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
    def create_limb_mod(self):
        """
        Build the mod of target PymelLimb
        """
        self.maya_controller.close_node_editor()
        self.model.limbs.target_limb_model.build_mod()

    @undoable
    @notify_user
    def delete_target_limb_model(self):
        """
        Delete all targeted pymel limbs
        """
        self.model.limbs.target_limb_model.delete()

    @undoable
    @notify_user
    def delete_target_limbs_guides(self):
        """
        Delete given limb's guide
        """
        self.model.limbs.target_limb_model.delete_guides()

    @undoable
    @notify_user
    def build_limb_rig(self):
        self.maya_controller.close_node_editor()
        self.model.limbs.target_limb_model.build_rig()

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
            # self.asset_controller.lock_limb_guide(guide)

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
            # self.asset_controller.unlock_limb_guide(guide)

    def update_pymel_limbs(self):
        """Run a check and a convert action on every pymel limbs in the scene"""
        for pymel_limb in self.asset_controller.get_pymel_limbs():
            updater = PymelLimbUpdater(pymel_limb)
            updater.check_missing_attributes()
            updater.run()
            updater.add_missing_guide_attributes()

    def get_item_color(self, item):
        """
        Get the color name based on the shape's overrideColor of given item.
        :param item: Maya transform
        :type item: pm.nt.Transform, pm.nt.Joint
        :return: color name
        :rtype: str
        """
        return self.maya_controller.get_item_color(item)
