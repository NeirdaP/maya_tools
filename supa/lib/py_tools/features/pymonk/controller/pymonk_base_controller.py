import warnings
import pprint

from smks_core.logging import LOGGER

from smks_core.pipe.path_tools import (get_task_asset_structure_file_path,
                                       prepare_directory,
                                       get_task_guides_file_path)
from smks_core.rigging.pymonk.assets.maya_asset import MayaAsset
from smks_core.utils.python.decorators import measure_elapsed_time

from smks_core.utils.python.json_tools import write_file
from smks_core.utils.python.json_tools import get_ordered_dict_from_file

from smks_core.utils.maya.decorators import undoable

from smks_core.shared_controllers.naming_convention_controller import (
    NamingConventionController)

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_updater \
    import PymelLimbUpdater
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs. \
    pymel_limb_exceptions import (ExistingGuidesError, ExistingModError,
                                  NoGuidesError, ParentingError,
                                  ExistingRigError)

from supa.lib.py_tools.features.pymonk.controller.\
    _abstract_pymonk_user_controller import AbstractPymonkUserController
from supa.lib.py_tools.features.pymonk.controller._view_controller import (
    ViewController)
from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import (
    ConfirmDialog)


warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PymonkBaseController(AbstractPymonkUserController):
    """
    Class that
    """
    def __init__(self, model, view):
        super().__init__()

        self._naming_convention_controller = NamingConventionController(model)
        self._view_controller = ViewController(view)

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

    def message(self, message):
        """
        Display given message in the Maya viewport
        :param message: text message to display
        :type message: str
        """
        self.maya_controller.display_hud_message(message)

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
        self.asset.apply_preset(asset_structure_dict)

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
        target_limb_models = self.model.limbs.target_limb_models
        for pymel_limb in target_limb_models:
            self.asset_controller.mirror_limb(pymel_limb)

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

        # apply preset
        self.delete_asset_limbs()

        # self.asset_controller.apply_preset(user_selected_asset_structure.dict)
        self.asset.apply_preset(user_selected_asset_structure.dict)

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

    def init_monitoring(self):
        pwc = self.progress_window_controller
        pwc.init_progress()

    def run_and_monitor(self, func, max):
        pwc = self.progress_window_controller
        pwc.progress = pwc.start_step(func, max_progress=max)

    @measure_elapsed_time
    @undoable
    @notify_user
    def build_asset_guides(self):
        """
        Create or rebuild asset guides for every limb of the asset
        """
        asset = self.asset
        try:
            asset.build_all_guides()
            self.message('Asset Guides have been successfully built.')
        except ExistingGuidesError as e:
            if self._get_user_confirm(f'{e}.\nWould you like to rebuild them?'):
                asset.delete_all_guides()
                asset.build_all_guides()
                self.message('Asset Guides have been successfully re-built.')
            else:
                raise e
        finally:
            self.maya_controller.set_maya_to_guides_mode()

    @undoable
    @notify_user
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        """
        # self.asset_controller.recursive_mirror_limbs(self.root_limb_model)
        self.asset.mirror_all_limbs()

    @undoable
    @notify_user
    def delete_asset_limbs(self):
        """
        Delete all children limbs of the root
        """
        for child in self.root_limb_model.get_children():
            self.asset_controller.recursive_delete_limbs(child)

    @undoable
    @notify_user
    def build_asset_mod(self):
        """
        Build the mod of every limb in the asset starting from the root.
        """

        # asset_depth = self.asset_controller.get_asset_depth
        asset_depth = self.asset.depth
        self.progress_window_controller.init_progress()
        root = self.root_limb_model
        message = 'Asset Mods have been successfully'
        try:
            self.progress_window_controller.progress = \
                self.progress_window_controller.start_step(
                    self.asset_controller.recursive_build_limb_mod,
                    max_progress=asset_depth)
            self.asset_controller.recursive_build_limb_mod(root)
            self.message(f'{message} built.')
        except ExistingModError as e:
            # If an ExistingModError occurs, ask user if rebuild is wanted
            if self._get_user_confirm(f'{e}.\nWould you like to rebuild them?'):
                # If yes, delete guides then run create function
                self.progress_window_controller.start_step(
                    self.delete_asset_rig, max_progress=asset_depth)
                self.delete_asset_rig()

                self.progress_window_controller.start_step(
                    self.asset_controller.recursive_build_limb_mod,
                    max_progress=asset_depth)
                self.asset_controller.recursive_build_limb_mod(root)
                self.message(f'{message} re-built.')
            else:
                # Otherwise, raise the error
                raise e
        finally:
            self.progress_window_controller.end_progress()

    @undoable
    @notify_user
    def create_limb_mod(self):
        """
        Build the mod of target PymelLimb
        """
        target_limb_model = self.model.limbs.target_limb_model
        LOGGER.debug('target_limb_model: {}'.format(target_limb_model))
        self.asset_controller.build_limb_mod(target_limb_model)

    @undoable
    @notify_user
    def delete_target_limb_model(self):
        """
        Delete all targeted pymel limbs
        """
        target_limb_models = self.model.limbs.target_limb_models
        for pymel_limb in target_limb_models:
            self.asset_controller.delete_limb(pymel_limb)

    @undoable
    @notify_user
    def delete_target_limbs_guides(self):
        """
        Delete given limb's guide
        """
        target_limb_models = self.model.limbs.target_limb_models
        for pymel_limb in target_limb_models:
            self.asset_controller.delete_limb_guides(pymel_limb)

    @undoable
    @notify_user
    def build_limb_rig(self):
        target_limb_models = self.model.limbs.target_limb_models
        for pymel_limb in target_limb_models:
            try:
                self.asset_controller.build_limb_rig(pymel_limb)
                # self.create_limb_guides(pymel_limb)
            except ExistingGuidesError as e:
                # If an ExistingGuidesError occurs, ask user if rebuild is
                # required
                dialog = ConfirmDialog(f'{e}.\nWould you like to rebuild them?')
                if dialog.exec_():
                    # If yes, delete guides then run create function
                    self.asset_controller.delete_limb_rig(pymel_limb)
                    self.asset_controller.build_limb_rig(pymel_limb)
                else:
                    # Otherwise, raise the error
                    raise e
            finally:
                self.maya_controller.set_maya_to_animation_mode()

    @undoable
    @notify_user
    def rebuild_limb(self):
        """
        Create given limb's guide
        """
        target_limb_models = self.model.limbs.target_limb_models
        for limb in target_limb_models:
            limb.rebuild()

    @undoable
    @notify_user
    def build_asset_rig(self):
        """
        Build the rig for every limb of the asset
        """
        asset_depth = self.asset_controller.get_asset_depth
        pwc = self.progress_window_controller
        pwc.init_progress()
        root = self.root_limb_model
        message = 'Asset Rig has been successfully'
        # build_function = self.asset_controller.recursive_build_limb_rig(root)
        build_function = self.asset.build_rig
        delete_function = self.asset.delete_rig

        try:
            pwc.start_step(build_function, max_progress=asset_depth)
            build_function()
            self.maya_controller.set_maya_to_animation_mode()
            self.message(f'{message} built.')
        except ExistingRigError as e:
            # If an ExistingRigError occurs, ask user if rebuild is wanted
            if self._get_user_confirm(f'{e}.\nWould you like to rebuild them?'):
                # If yes, delete guides then run build function once more
                pwc.start_step(delete_function, max_progress=asset_depth)
                delete_function()
                pwc.start_step(build_function, max_progress=asset_depth)
                build_function()
                self.message(f'{message} re-built.')
            else:
                # Otherwise, raise the error
                raise e
        finally:
            pwc.end_progress()
            self.maya_controller.set_maya_to_animation_mode()

    def delete_asset_rig(self):
        """
        Delete the rig for every limb of the asset
        """
        self.asset_controller.recursive_delete_limb_rig(self.root_limb_model)
        message = 'Delete asset rig complete'
        return message

    def set_controller(self):
        self.view.set_controller(self)

    def show_view(self):
        self.view_controller.show_view()

    @undoable
    @notify_user
    def lock_selected_guides(self):
        """
        Lock selected guides
        """
        selected_guides = self.maya_controller.selected_guides
        LOGGER.info(f'Locking {len(selected_guides)} selected guides...')
        for guide in selected_guides:
            self.asset_controller.lock_limb_guide(guide)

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
            self.asset_controller.unlock_limb_guide(guide)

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
