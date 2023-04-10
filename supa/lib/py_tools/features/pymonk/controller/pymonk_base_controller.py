import os
import warnings
import pprint

from smks_core.logging import LOGGER
from smks_core.pipe.kabaret_tools import PipeTaskTypeError

from smks_core.pipe.path_tools import get_task_asset_structure_file_path, \
    prepare_directory, get_task_guides_file_path
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymonk_maya_controller import \
    PymonkMayaController

from smks_core.utils.maya import display

from smks_core.utils.maya.decorators import undoable
from smks_core.utils.maya.progress_window_controller import \
    ProgressWindowController
from smks_core.utils.maya.xforms import set_world_matrix

from smks_core.rigging.pymonk.asset_structures import AssetStructures
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.asset_controller import AssetController
from smks_core.rigging.pymonk.limb_settings import LimbSettings
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingGuidesError, ExistingModError, NoGuidesError, ParentingError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingRigError
from smks_core.shared_controllers.pipe_controller import PipeController
from smks_core.shared_controllers.naming_convention_controller import \
    NamingConventionController

from smks_core.utils.python.json_tools import write_file, \
    get_ordered_dict_from_file
from supa.lib.py_tools.features.pymonk.view.dialogs.mirror_limbs_dialog import \
    MirrorLimbsDialog

from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import \
    ConfirmDialog
from supa.lib.py_tools.features.pymonk.controller._view_controller import \
    ViewController
from supa.lib.py_tools.features.pymonk.view.context_menus.\
    selection_context_menu import SelectContextMenu
from supa.lib.py_tools.features.pymonk.view.dialogs.set_parameters_dialog \
    import SetParametersDialog


warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PymonkBaseController(object):
    def __init__(self, model, view):
        super(PymonkBaseController, self).__init__()
        self._naming_convention_controller = NamingConventionController(model)
        self._asset_controller = AssetController()
        self._view_controller = ViewController(view)
        self._maya_controller = PymonkMayaController()
        self._pipe_controller = PipeController()
        self._progress_window_controller = ProgressWindowController()

    @property
    def naming_convention_controller(self):
        return self._naming_convention_controller

    @property
    def view_controller(self):
        return self._view_controller

    @property
    def asset_controller(self):
        return self._asset_controller

    @property
    def pipe_controller(self):
        return self._pipe_controller

    @property
    def maya_controller(self):
        return self._maya_controller

    @property
    def model(self):
        return self.naming_convention_controller.model

    @property
    def progress_window_controller(self):
        return self._progress_window_controller

    @property
    def ui_naming_convention_name(self):
        return self.naming_convention_controller.ui_naming_convention_name

    @property
    def ui_side(self):
        return self.naming_convention_controller.ui_side

    @property
    def view(self):
        return self.view_controller.view

    @property
    def asset_name(self):
        return self.asset_controller.asset_name

    @property
    def root_pymel_limb(self):
        return self.asset_controller.root_pymel_limb

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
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
                pre_filled_name = self.pipe_controller.get_kabaret_asset_name()
            except Exception as e:
                LOGGER.warning(str(e))
        return self.view_controller.get_asset_name(pre_filled_name)

    def _get_user_limb_type_input(self):
        """
        Query a custom limb type from user
        :return: any custom limb name
        :rtype: str
        """
        return self.view_controller.get_custom_limb_type()

    def _get_user_limb_type(self):
        """
        Query a limb type from user
        :return: limb type name
        :rtype: str
        """
        limb_names = LimbSettings.get_names()
        for name in limb_names:
            LOGGER.debug(f'name: {name}')
        limb_type_menu = SelectContextMenu(limb_names)
        limb_type = self.view.place_and_open_context_menu(limb_type_menu)
        return limb_type

    @staticmethod
    def _get_user_custom_shapes():
        """
        Ask user if he want to mirror custom shapes
        :return:
        :rtype:
        """
        dialog = MirrorLimbsDialog('Would you like to mirror custom shapes or '
                                   'keep circle with radius attribute instead?')
        result = dialog.exec_()
        LOGGER.info(f'result: {result}')
        if result:
            return result

    def _get_user_asset_structure(self):
        """
        Ask user to select an asset_structure
        :return: selected asset_structure
        :rtype: AssetStructure
        """
        asset_structures = AssetStructures()
        # dialog = SelectListDialog(asset_structures.names())
        # dialog.exec_()
        asset_structure_menu = SelectContextMenu(
            asset_structures.names(), color=PymonkEnum.YELLOW)
        asset_structure_menu.set_controller(self)
        selected_asset_structure_name = \
            self.view.place_and_open_context_menu(
                asset_structure_menu)
        asset_structure = AssetStructures.get_from_name(
            selected_asset_structure_name)
        return asset_structure

    def _get_asset_structure_export_file_path(self, load=False):
        default_path = get_task_asset_structure_file_path()
        if default_path is None:
            raise UserCancelledWarning('No path selected.')
        LOGGER.info(f'default_path: {default_path}')
        prepare_directory(default_path)
        return self.maya_controller.get_json_file_path(load, default_path)

    def _get_guides_export_file_path(self, load=False):
        default_path = get_task_guides_file_path()
        prepare_directory(default_path)
        return self.maya_controller.get_json_file_path(load, default_path)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @staticmethod
    def _get_user_confirm(message):
        dialog = ConfirmDialog(message)
        return dialog.exec_()

    @staticmethod
    def message(message):
        LOGGER.info(message)
        print(message)
        display.message(message)

    def export_asset_structure(self):
        """
        Export asset structure
        """
        user_file_path = self._get_asset_structure_export_file_path(load=False)
        LOGGER.info(f'user_file_path: {user_file_path}')
        write_file(self.asset_controller.get_asset_structure(extended=True),
                   user_file_path)

    def export_preset_from_asset_structure(self):
        """
        Export a new preset from current asset structure.
        """
        user_file_path = self._get_asset_structure_export_file_path(load=False)
        LOGGER.info(f'user_file_path: {user_file_path}')
        write_file(self.asset_controller.get_asset_structure(extended=False),
                   user_file_path)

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
                self.root_pymel_limb, guides_matrix_dict)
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
        self.asset_controller.create_asset(
            asset_name=self._get_user_name_input(),
            naming_convention_name=self.ui_naming_convention_name)

        # info_dialog = smart_dialogs.InfoDialog(
        #     'Facial AutoRig performed successfully.')
        # info_dialog.exec_()

    @undoable
    @notify_user
    def rename_asset(self):
        """
        Rename existing asset by setting a new name in the
        'asset_name' attribute of the 'root' LimbLoc instance in the scene.
        :return:
        :rtype:
        """
        self.asset_controller.asset_name = self._get_user_name_input()

    def add_child_limb_on_hovered(self):
        """
        Create a new limb and add it as a child of hovered limb
        """
        LOGGER.debug('Asking user for new child\'s limb type...')
        user_limb_type = self._get_user_limb_type()
        LOGGER.debug(f'child type: {user_limb_type}')

        if user_limb_type == PymonkEnum.CUSTOM:
            user_custom_limb_type = self._get_user_limb_type_input()
            LOGGER.info(f'user_custom_limb_type: {user_custom_limb_type}')
            child_limb_settings = LimbSettings.get_from_name(
                user_custom_limb_type)
        else:
            child_limb_settings = LimbSettings.get_from_name(user_limb_type)
        LOGGER.info(f'child_limb_settings: {child_limb_settings}')
        LOGGER.info(f'child_limb_settings.limb_type:'
                    f' {child_limb_settings.limb_type}')

        target_pymel_limbs = self.model.limbs.target_pymel_limbs
        LOGGER.debug(f'target_pymel_limbs: {target_pymel_limbs}')
        for parent_pymel_limb in target_pymel_limbs:
            self.asset_controller.add_child_limb_of_type(
                parent_pymel_limb, child_limb_settings)

    def parent_selected_limbs(self):
        """
        Parent every selected limb to the last limb selected.
        """
        selected_pymel_limbs = self.model.limbs.selected_pymel_limbs
        if len(selected_pymel_limbs) < 2:
            raise ParentingError(f'Expected at least two limbs selected to '
                                 f'perform parenting, got '
                                 f'{selected_pymel_limbs}.')
        new_parent = selected_pymel_limbs[-1]
        children = selected_pymel_limbs[:-1]
        for child in children:
            child.set_parent(new_parent)

    def set_follower_limbs(self):
        """
        Set each selected limb as a follower of the last limb selected.
        """
        selected_pymel_limbs = self.model.limbs.selected_pymel_limbs
        if len(selected_pymel_limbs) < 2:
            raise ParentingError(f'Expected at least two limbs selected to '
                                 f'perform set_follower, '
                                 f'got {selected_pymel_limbs}.')
        leader = selected_pymel_limbs[-1]
        followers = selected_pymel_limbs[:-1]
        for follower in followers:
            leader.add_follower(follower)

    def mirror_limb(self):
        target_pymel_limbs = self.model.limbs.target_pymel_limbs
        LOGGER.debug(f'target_pymel_limbs: {target_pymel_limbs}')
        for pymel_limb in target_pymel_limbs:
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
        if self.root_pymel_limb.get_children():
            dialog = ConfirmDialog(
                'Root already has attached limbs that may be overwritten by new'
                'preset.\nDo you want to continue?')
            if not dialog.exec_():
                raise UserCancelledWarning()

        # apply preset
        self.delete_asset_limbs()
        self.asset_controller.apply_preset(user_selected_asset_structure.dict)

    @undoable
    @notify_user
    def delete_asset_guides(self):
        """
        Delete all asset guides
        """
        self.asset_controller.recursive_delete_limb_guides(self.root_pymel_limb)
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
        self.asset_controller.parent_limb(limb, parent_limb)

    @undoable
    @notify_user
    def set_pymel_limb_attributes(self):
        """
        Display a window to modify settable PymelLimb attributes
        """
        if len(self.model.limbs.selected_pymel_limbs) > 1:
            raise IndexError('Expected single pymel limb, got {}'.format(
                len(self.model.limbs.selected_pymel_limbs)))

        pymel_limb = self.model.limbs.selected_pymel_limbs[0]

        limb_type_dialog = SetParametersDialog()
        limb_type_dialog.set_controller(self)
        if not limb_type_dialog.exec_():
            raise UserCancelledWarning()
        # pymel_limb.segments.set(self.model_controller.model.user_segments)
        # pymel_limb.ik_fk.set(self.model_controller.model.user_ik_fk)
        # pymel_limb.orient_switch.set(
        #     self.model_controller.model.user_orient_switch)
        pymel_limb.set_attributes_from_dict(
            self.model.limbs.user_attributes_dict)
        global_index = pymel_limb.get_attribute(
            AttributesEnum.GLOBAL_INDEX).get()
        LOGGER.info(f'pymel_limb (t1): {pymel_limb}')
        self.asset_controller.rename_existing_pymel_limbs_of_same_type(
            limb_type=pymel_limb.otherType.get(),
            side=pymel_limb.get_side_name())
        LOGGER.info(f'pymel_limb (t2): {pymel_limb}')

    @undoable
    @notify_user
    def build_asset_guides(self):
        """
        Create or rebuild asset guides for every limb of the asset
        """
        asset_depth = self.asset_controller.get_asset_depth
        self.progress_window_controller.init_progress()
        try:
            self.progress_window_controller.progress = \
                self.progress_window_controller.start_step(
                    self.asset_controller.recursive_build_limb_guides,
                    max_progress=asset_depth)
            self.asset_controller.recursive_build_limb_guides(
                self.root_pymel_limb)
            self.message('Asset Guides have been successfully built.')
        except ExistingGuidesError as e:
            # If an ExistingGuidesError occurs, ask user if rebuild is wanted
            if self._get_user_confirm(f'{e}.\nWould you like to rebuild them?'):
                # If yes, delete guides then run create function
                self.progress_window_controller.start_step(
                    self.asset_controller.recursive_delete_limb_guides,
                    max_progress=asset_depth)
                self.delete_asset_guides()
                self.progress_window_controller.start_step(
                    self.asset_controller.recursive_build_limb_guides,
                    max_progress=asset_depth)
                self.asset_controller.recursive_build_limb_guides(
                    self.root_pymel_limb)
                self.message('Asset Guides have been successfully re-built.')
            else:
                # Otherwise, raise the error
                raise e
        finally:
            self.progress_window_controller.end_progress()
            self.maya_controller.set_maya_to_guide_mode()

    @undoable
    @notify_user
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        """
        self.asset_controller.recursive_mirror_limbs(self.root_pymel_limb)

    @undoable
    @notify_user
    def delete_asset_limbs(self):
        """
        Delete all children limbs of the root
        """
        for child in self.root_pymel_limb.get_children():
            self.asset_controller.recursive_delete_limbs(child)

    @undoable
    @notify_user
    def build_asset_mod(self):
        """
        Build the mod of every limb in the asset starting from the root.
        """

        asset_depth = self.asset_controller.get_asset_depth
        self.progress_window_controller.init_progress()
        root = self.root_pymel_limb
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
        target_pymel_limb = self.model.limbs.target_pymel_limb
        LOGGER.debug('target_pymel_limb: {}'.format(target_pymel_limb))
        self.asset_controller.build_limb_mod(target_pymel_limb)

    @undoable
    @notify_user
    def delete_target_pymel_limb(self):
        """
        Delete all targeted pymel limbs
        """
        target_pymel_limbs = self.model.limbs.target_pymel_limbs
        LOGGER.debug(f'target_pymel_limbs: {target_pymel_limbs}')
        for pymel_limb in target_pymel_limbs:
            self.asset_controller.delete_limb(pymel_limb)

    @undoable
    @notify_user
    def delete_limb_guides(self):
        """
        Delete given limb's guide
        """
        target_pymel_limbs = self.model.limbs.target_pymel_limbs
        LOGGER.debug(f'target_pymel_limbs: {target_pymel_limbs}')
        for pymel_limb in target_pymel_limbs:
            self.asset_controller.delete_limb_guides(pymel_limb)

    @undoable
    @notify_user
    def build_limb_rig(self):
        target_pymel_limbs = self.model.limbs.target_pymel_limbs
        LOGGER.debug('target_pymel_limbs: {}'.format(target_pymel_limbs))
        for pymel_limb in target_pymel_limbs:
            try:
                self.asset_controller.build_limb_rig(pymel_limb)
                # self.create_limb_guides(pymel_limb)
            except ExistingGuidesError as e:
                # If an ExistingGuidesError occurs, ask user if rebuild is
                # required
                dialog = ConfirmDialog(
                    '{}.\nWould you like to rebuild them?'.format(e))
                if dialog.exec_():
                    # If yes, delete guides then run create function
                    self.asset_controller.delete_limb_rig(pymel_limb)
                    self.asset_controller.build_limb_rig(pymel_limb)
                else:
                    # Otherwise, raise the error
                    raise e
            finally:
                self.maya_controller.set_maya_to_anim_mode()

    @undoable
    @notify_user
    def delete_hovered_limb_rig(self):
        """
        Delete hovered limb's rig
        """
        target_pymel_limbs = self.model.limbs.target_pymel_limbs
        LOGGER.debug('target_pymel_limbs: {}'.format(target_pymel_limbs))
        for pymel_limb in target_pymel_limbs:
            self.asset_controller.delete_limb_rig(pymel_limb)

    @undoable
    @notify_user
    def rebuild_limb(self):
        """
        Create given limb's guide
        """
        target_pymel_limbs = self.model.limbs.target_pymel_limbs
        LOGGER.debug('target_pymel_limbs: {}'.format(target_pymel_limbs))
        for limb in target_pymel_limbs:
            limb.rebuild()

    @undoable
    @notify_user
    def build_asset_rig(self):
        """
        Build the rig for every limb of the asset
        """
        asset_depth = self.asset_controller.get_asset_depth
        self.progress_window_controller.init_progress()
        root = self.root_pymel_limb
        message = 'Asset Rig has been successfully'

        try:
            self.progress_window_controller.progress = \
                self.progress_window_controller.start_step(
                    self.asset_controller.recursive_build_limb_rig,
                    max_progress=asset_depth)
            self.asset_controller.recursive_build_limb_rig(root)
            self.maya_controller.set_maya_to_anim_mode()
            self.message(f'{message} built.')
        except ExistingRigError as e:
            # If an ExistingRigError occurs, ask user if rebuild is wanted
            if self._get_user_confirm(f'{e}.\nWould you like to rebuild them?'):
                # If yes, delete guides then run create function
                self.progress_window_controller.start_step(
                    self.delete_asset_rig, max_progress=asset_depth)
                self.delete_asset_rig()
                self.progress_window_controller.start_step(
                    self.asset_controller.recursive_build_limb_rig,
                    max_progress=asset_depth)
                self.asset_controller.recursive_build_limb_rig(root)
                self.message(f'{message} re-built.')
            else:
                # Otherwise, raise the error
                raise e
        finally:
            self.progress_window_controller.end_progress()
            self.maya_controller.set_maya_to_anim_mode()

    def delete_asset_rig(self):
        """
        Delete the rig for every limb of the asset
        """
        self.asset_controller.recursive_delete_limb_rig(self.root_pymel_limb)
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

