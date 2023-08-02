import warnings
import pprint

from abc import abstractmethod

from smks_core.pipe.path_tools import get_task_asset_structure_file_path, \
    prepare_directory, get_task_guides_file_path
from smks_core.rigging.pymonk.assets.maya_asset import MayaAsset
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_updater \
    import PymelLimbUpdater

from smks_core.rigging.pymonk.assets.asset_structures import AssetStructures
from smks_core.rigging.pymonk.limbs.settings import LimbSettingsManager
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import ExistingModError, \
    NoGuidesError, ParentingError, ExistingRigError
from smks_core.utils.python.dict_tools import get_dict_key_from_value
from smks_core.utils.python.json_tools import write_file

from smks_core.logging import LOGGER, SPACE
from smks_core.rigging.pymonk.limbs.limb_models.maya_limb_model import \
    MayaLimbModel
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.utils.maya.decorators import undoable

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import ExistingGuidesError
from smks_core.utils.python.json_tools import get_ordered_dict_from_file
from supa.lib.py_tools.features.pymonk.controller.exceptions import \
    MoreThaOneLimbError, MoreThaOneAnimError
from supa.lib.py_tools.features.pymonk.controller.pymonk_base_controller import \
    PymonkBaseController
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_items._abstract_graph_node_sub_part import \
    _AbstractAnim
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_items.exceptions import \
    UnregisteredNodeError
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_items.graph_node import \
    GraphNode
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_items.graph_node_sub_parts import \
    FkAnim, IkAnim, LeaderAnim, FollowerAnim
from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.graph_items.limb_graph_node import \
    LimbNode

from supa.lib.py_tools.features.pymonk.view.dialogs.mirror_limbs_dialog import \
    MirrorLimbsDialog

from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog \
    import ConfirmDialog
from supa.lib.py_tools.features.pymonk.view.context_menus.\
    selection_context_menu import SelectContextMenu
from supa.lib.py_tools.features.pymonk.view.dialogs.set_parameters_dialog \
    import SetParametersDialog


warnings.filterwarnings("ignore", category=UserCancelledWarning)


class _AbstractPymonkViewController(PymonkBaseController):
    """
    Class that
    """
    class ModesEnum:
        LIMBS = 'Limbs'
        GUIDES = 'Guides'
        ANIMS = 'Anims'

    def __init__(self, model, view):
        super(_AbstractPymonkViewController, self).__init__(model, view)
        self.modes = (self.ModesEnum.LIMBS, self.ModesEnum.GUIDES,
                      self.ModesEnum.ANIMS)

        self.mode_callbacks = {self.ModesEnum.LIMBS: self.set_limbs_mode,
                               self.ModesEnum.GUIDES: self.set_guides_mode,
                               self.ModesEnum.ANIMS: self.set_animation_mode}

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
        limb_names = LimbSettingsManager.get_names()
        for name in limb_names:
            LOGGER.debug(f'name: {name}')
        limb_type_menu = SelectContextMenu(limb_names)
        limb_type = self.view.place_and_open_context_menu(limb_type_menu)
        return limb_type

    @staticmethod
    def _get_user_custom_shapes():
        """
        Ask user to choose if custom shapes should be mirrored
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
        self.maya_controller.message(message)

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
        """
        self.asset_controller.asset_name = self._get_user_name_input()

    def add_child_limb_on_hovered(self):
        """
        Ask user for a limb type, create a new limb of this type and add it as
        a child of hovered limb.
        """
        LOGGER.debug('Asking user for new child\'s limb type...')
        user_limb_type = self._get_user_limb_type()
        LOGGER.debug(f'child type: {user_limb_type}')

        if user_limb_type == PymonkEnum.CUSTOM:
            user_custom_limb_type = self._get_user_limb_type_input()
            LOGGER.info(f'user_custom_limb_type: {user_custom_limb_type}')
            child_limb_settings = LimbSettingsManager.get_from_name(
                user_custom_limb_type)
        else:
            child_limb_settings = LimbSettingsManager.get_from_name(
                user_limb_type)
        LOGGER.info(f'child_limb_settings: {child_limb_settings}')
        LOGGER.info(f'child_limb_settings.limb_type:'
                    f' {child_limb_settings.limb_type}')

        target_limb_models = self.model.limbs.target_limb_models
        LOGGER.debug(f'target_limb_models: {target_limb_models}')
        for parent_pymel_limb in target_limb_models:
            self.asset_controller.add_child_limb_of_type(
                parent_pymel_limb, child_limb_settings)

    def parent_selected_limbs(self):
        """
        Parent every selected limb to the last limb selected.
        """
        selected_limb_models = self.get_selected_limb_models()
        if len(selected_limb_models) < 2:
            raise ParentingError(f'Expected at least two limbs selected to '
                                 f'perform parenting, got '
                                 f'{selected_limb_models}.')
        new_parent = selected_limb_models[-1]
        children = selected_limb_models[:-1]
        for child in children:
            child.set_parent(new_parent)

    def set_follower_limbs(self):
        """
        Set each selected limb as a follower of the last limb selected.
        """
        selected_limb_models = self.get_selected_limb_models()
        if len(selected_limb_models) < 2:
            raise ParentingError(f'Expected at least two limbs selected to '
                                 f'perform set_follower, '
                                 f'got {selected_limb_models}.')
        leader = selected_limb_models[-1]
        followers = selected_limb_models[:-1]
        for follower in followers:
            leader.add_follower(follower)

    def mirror_limb(self):
        target_limb_models = self.model.limbs.target_limb_models
        LOGGER.debug(f'target_limb_models: {target_limb_models}')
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
        self.asset_controller.apply_preset(user_selected_asset_structure.dict)

    @undoable
    @notify_user
    def delete_asset_guides(self):
        """
        Delete all asset guides
        """
        self.asset_controller.recursive_delete_limb_guides(self.root_limb_model)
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
                self.root_limb_model)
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
                    self.root_limb_model)
                self.message('Asset Guides have been successfully re-built.')
            else:
                # Otherwise, raise the error
                raise e
        finally:
            self.progress_window_controller.end_progress()
            self.maya_controller.set_maya_to_guides_mode()

    @undoable
    @notify_user
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        """
        self.asset_controller.recursive_mirror_limbs(self.root_limb_model)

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

        asset_depth = self.asset_controller.get_asset_depth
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
        LOGGER.debug(f'target_limb_models: {target_limb_models}')
        for pymel_limb in target_limb_models:
            self.asset_controller.delete_limb(pymel_limb)

    @undoable
    @notify_user
    def delete_target_limbs_guides(self):
        """
        Delete given limb's guide
        """
        target_limb_models = self.model.limbs.target_limb_models
        LOGGER.debug(f'target_limb_models: {target_limb_models}')
        for pymel_limb in target_limb_models:
            self.asset_controller.delete_limb_guides(pymel_limb)

    @undoable
    @notify_user
    def build_limb_rig(self):
        target_limb_models = self.model.limbs.target_limb_models
        LOGGER.debug('target_limb_models: {}'.format(target_limb_models))
        for pymel_limb in target_limb_models:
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
                self.maya_controller.set_maya_to_animation_mode()

    @undoable
    @notify_user
    def delete_hovered_limb_rig(self):
        """
        Delete hovered limb's rig
        """
        target_limb_models = self.model.limbs.target_limb_models
        LOGGER.debug('target_limb_models: {}'.format(target_limb_models))
        for pymel_limb in target_limb_models:
            self.asset_controller.delete_limb_rig(pymel_limb)

    @undoable
    @notify_user
    def rebuild_limb(self):
        """
        Create given limb's guide
        """
        target_limb_models = self.model.limbs.target_limb_models
        LOGGER.debug('target_limb_models: {}'.format(target_limb_models))
        for limb in target_limb_models:
            limb.rebuild()

    @undoable
    @notify_user
    def build_asset_rig(self):
        """
        Build the rig for every limb of the asset
        """
        asset_depth = self.asset_controller.get_asset_depth
        self.progress_window_controller.init_progress()
        root = self.root_limb_model
        message = 'Asset Rig has been successfully'

        try:
            self.progress_window_controller.progress = \
                self.progress_window_controller.start_step(
                    self.asset_controller.recursive_build_limb_rig,
                    max_progress=asset_depth)
            self.asset_controller.recursive_build_limb_rig(root)
            self.maya_controller.set_maya_to_animation_mode()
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

    def get_selected_limb_models(self):
        selected_graph_nodes = self.current_model.selected_graph_nodes
        return self.get_limb_models_from_nodes(selected_graph_nodes)

    def get_selected_anims(self):
        selected_graph_nodes = self.current_model.selected_graph_nodes
        return self.get_anim_from_nodes(selected_graph_nodes)

    def get_last_selected_limb_model(self):
        try:
            return self.get_selected_limb_models()[-1]
        except IndexError:
            return None

    @property
    def last_selected_limb(self):
        limb_model = self.asset_controller.get_last_selected_limb_model()
        if not limb_model:
            return None
        limb = self.model.limbs.get(limb_model)
        if limb is None:
            limb = self.asset_controller.get_initialized_pymel_limb(
                limb_model)
            self.model.register_limb(limb, limb_model)
            return limb

    @property
    def last_selected_limb_color(self):
        return self.last_selected_limb.color

    @property
    def last_selected_limb_name(self):
        if self.last_selected_limb:
            return self.last_selected_limb.name
        else:
            return None

    @property
    def last_selected_limb_parent(self):
        if self.last_selected_limb:
            return self.last_selected_limb.parent
        else:
            return None

    @property
    def hovered_limb_models(self):
        """pymel_limbs corresponding to the graph nodes currently hovered by
        user mouse in the graph view.
        Note: if a contextMenu is cast, this property returns an empty list.
        To act on hovered_limb_models when a contextMenu is active, please
        use target_limb_models property instead."""
        return self.get_hovered_limb_models()

    def add_position_to_update(self, node, position):
        """
        Add a tuple of PymelLimb and position based on given node and position,
        in self._positions_to_update list attribute.
        :param node: node instance
        :type node: Node
        :param position: 2D position (x, y)
        :type position: tuple, list
        """
        assert isinstance(node, GraphNode), f'Expected a GraphNode, got: ' \
                                            f'{node} of type: {type(node)}.'
        # limb_model = self.get_limb_model_from_node(node)
        self.current_model.add_position_to_update(node, position)

    @property
    def hovered_limb_nodes(self):
        return [node for node in self.model.hovered_graph_nodes
                if isinstance(node, LimbNode)]

    def get_node_from_limb_model(self, limb_model):
        """
        Return the graph node instance associated with given limb_model in
        self._nodes dict.
        :param limb_model: PymelLimb instance
        :type limb_model: PymelLimb
        :return: graph node
        :rtype: QGraphicsItem
        """
        if limb_model is None:
            return None
        # limb_model_controller = PymelLimbController()
        # limb_model_controller.check_limb_model(limb_model)
        return self.current_model.nodes.get(limb_model)

    def set_hovered_as_target(self):
        """
        Set currently hovered limb_models as target_limb_models
        :return:
        :rtype:
        """
        hovered_limb_models = self.get_hovered_limb_models()
        LOGGER.info(f'hovered_limb_models ({len(hovered_limb_models)}): '
                    f'{hovered_limb_models}')
        self.current_model.target_limb_models = set(hovered_limb_models)
        target_limb_models = self.current_model.target_limb_models
        LOGGER.info(f'target_limb_models ({len(target_limb_models)})')
        for limb_model in target_limb_models:
            LOGGER.info(f'    - {limb_model}')

    def get_nodes_from_limb_models(self, limb_models):
        return [self.get_node_from_limb_model(limb_model) for limb_model in
                limb_models]

    def get_hovered_anims(self):
        hovered_graph_nodes = self.current_model.hovered_graph_nodes

        LOGGER.info(f'hovered_graph_nodes ({len(hovered_graph_nodes)})')
        for graph_node in hovered_graph_nodes:
            LOGGER.info(f'    - {graph_node}')

        return self.get_anim_from_nodes(hovered_graph_nodes)

    @property
    def hovered_fk_anims(self):
        return [node for node in self.model.hovered_graph_nodes
                if isinstance(node, FkAnim)]

    @property
    def hovered_ik_anims(self):
        return [node for node in self.model.hovered_graph_nodes
                if isinstance(node, IkAnim)]

    @property
    def hovered_leader_anims(self):
        return [node for node in self.model.hovered_graph_nodes
                if isinstance(node, LeaderAnim)]

    @property
    def hovered_follower_anims(self):
        return [node for node in self.model.hovered_graph_nodes
                if isinstance(node, FollowerAnim)]

    @property
    def hovered_limbs(self):
        return list(map(MayaLimb, self.hovered_limb_models))

    def get_limb_model_from_node(self, node):
        """
        Return the ModelLimb associated with given graph node instance in
        self._nodes dict.
        :param node: graph node.
        :type node: Node
        :return: LimbModel instance.
        :rtype: LimbModel
        """
        if node is None:
            return None

        assert self.current_model, f'Expected a current_model, got: ' \
                                   f'{self.current_model}'
        model = self.current_model
        assert isinstance(node, LimbNode), \
            f'Expected a node of type {LimbNode}, got: {node} (type: ' \
            f'{type(node)}.'
        try:
            limb_model = get_dict_key_from_value(model.nodes, node)
        except StopIteration as e:
            raise UnregisteredNodeError(f'Unable to get limb_model from node '
                                        f'{node}. Please register node with '
                                        f'the register_node() method.')
        if limb_model is None:
            raise RuntimeError(f'Expected a limb_model from node {node}, got '
                               f'{limb_model}.')
        return limb_model

    def get_limb_models_from_nodes(self, nodes):
        return [self.get_limb_model_from_node(node) for node in nodes
                if isinstance(node, LimbNode)]

    def get_hovered_limb_models(self):
        """
        Return a list of LimbLoc instances associated with hovered graph_node
        from the graphics view
        :return: list of LimbLoc instances associated with hovered graph nodes
        :rtype: list
        """
        hovered_graph_nodes = self.current_model.hovered_graph_nodes
        return self.get_limb_models_from_nodes(hovered_graph_nodes)

    def get_anim_from_node(self, node):
        """
        Return the Maya Anim Controller associated with given graph node
        instance in self._nodes dict.
        :param node: graph node.
        :type node: Node
        :return: LimbModel instance.
        :rtype: LimbModel
        """
        if node is None:
            return None
        assert self.current_model, f'Expected a current_model, got: ' \
                                   f'{self.current_model}'
        model = self.current_model
        assert isinstance(node, _AbstractAnim), \
            f'Expected a node of type {_AbstractAnim}, got: {node} (type: ' \
            f'{type(node)}.'
        try:
            limb_model = get_dict_key_from_value(model.nodes, node)
        except StopIteration as e:
            raise UnregisteredNodeError(f'Unable to get limb_model from node '
                                        f'{node}. Please register node with '
                                        f'the register_node() method.')
        if limb_model is None:
            raise RuntimeError(f'Expected a limb_model from node {node}, got '
                               f'{limb_model}.')
        return limb_model

    def get_anim_from_nodes(self, nodes):
        return [self.get_anim_from_node(node) for node in nodes
                if isinstance(node, _AbstractAnim)]

    @property
    def hovered_anims(self):
        hovered_graph_nodes = self.current_model.hovered_graph_nodes

        LOGGER.info(f'hovered_graph_nodes ({len(hovered_graph_nodes)})')
        for graph_node in hovered_graph_nodes:
            LOGGER.info(f'    - {graph_node}')

        return self.get_anim_from_nodes(hovered_graph_nodes)

    @property
    def hovered_limb(self):
        hovered_limbs = self.hovered_limbs
        if not hovered_limbs:
            return None
        amount = len(hovered_limbs)
        if amount > 1:
            raise MoreThaOneLimbError(f'Expected ony one hovered limb, got: '
                                      f'{amount}.')
        return hovered_limbs[0]

    @property
    def hovered_anim(self):
        hovered_anims = self.hovered_anims
        if not hovered_anims:
            return None
        amount = len(hovered_anims)
        if amount > 1:
            raise MoreThaOneAnimError(f'Expected ony one hovered anim, got: '
                                      f'{amount}.')
        return hovered_anims[0]

    @property
    def target_limb_models(self):
        return self.view.current_graph.model.target_limb_models

    @property
    def target_limbs(self):
        return list(map(MayaLimb, self.target_limb_models))

    @property
    def guides_root_grp(self):
        return self.root_limb_model.get_connected_element('guides_root_grp')

    @property
    def anim_grp(self):
        return self.root_limb_model.get_connected_element('anim_grp')

    @property
    def system_grp(self):
        return self.root_limb_model.get_connected_element('system_grp')

    @property
    def current_root_limb_model(self):
        current_index = self.model.current_root_limb_model_index
        return self.root_limb_models[current_index]

    @property
    def current_asset(self):
        return MayaAsset(self.current_root_limb_model)

    @abstractmethod
    def _get_context_menu(self):
        raise NotImplementedError('Please implement first.')

    @staticmethod
    def get_edge_color(limb):
        edge_color = PymonkEnum.GREY
        if limb.is_followed:
            edge_color = PymonkEnum.YELLOW
        LOGGER.debug(f'Returning {edge_color}')
        return edge_color

    def _recursive_draw_limb(self, graph, limb_model, parent_limb_model=None,
                             indent=0):
        """
        Recursive function that goes through all children limbs in given
        limb's hierarchy.
        :param limb_model: PymelLimb instance
        :type limb_model: PymelLimb
        :param parent_limb_model: parent limb, optional
        :type parent_limb_model: PymelLimb or None
        :param indent: logging only indentation depth
        :type indent: int
        :raise ValueError: if pymel_limb is False (Empty or None)
        """
        assert graph, f'Expected a graph, got: {graph}'

        if not isinstance(limb_model, MayaLimbModel):
            raise ValueError(f'Expected a limb_model, got {limb_model}')
        self.asset_controller.check_pymel_limb(limb_model)

        # Set new node's position
        parent_node = self.get_node_from_limb_model(parent_limb_model)

        limb = MayaLimb(limb_model)

        edge_color = self.get_edge_color(limb)
        node = graph.draw_limb(limb_model, limb, edge_color,
                               parent_node=parent_node)

        # Get limb's children
        children = limb_model.get_children()
        for child in children:
            # Recursively draw children (if any)
            self._recursive_draw_limb(graph, child,
                                      parent_limb_model=limb_model,
                                      indent=indent + 1)

    def get_and_open_context_menu(self):
        """
        Get the appropriate context menu (Limb of Asset) and then ask the
        view to place it
        """
        menu = self._get_context_menu()
        self.view.place_and_open_context_menu(menu)

    # @staticmethod
    # def get_node_settings_from_limb(limb, indent=0):
    #
    #     """
    #     Get a dict of keyword arguments for node settings based on limb's
    #     attributes.
    #     :param limb: limb_model associated with node
    #     :type limb: MayaLimb
    #     :param indent:
    #     :type indent: int
    #     :return: node setting as a keyword arguments dict.
    #     :rtype: dict
    #     """
    #     ind = Indent(indent)
    #     kwargs = {'label': limb.label, 'limb_color': limb.color,
    #               'edge_color': limb.edge_color}
    #     # Apply other node settings
    #     settings = (AttributesEnum.SEGMENTS,
    #                 AttributesEnum.GRAPH_DIRECTION,
    #                 AttributesEnum.ADD_FK,
    #                 AttributesEnum.ADD_IK,
    #                 AttributesEnum.ADD_RIBBON,
    #                 AttributesEnum.ADD_IK_SPLINE)
    #     # missing_attributes = []
    #     for attr_name in settings:
    #         LOGGER.info(f"{ind.nt(1)}Getting {limb}.{attr_name}...")
    #         value = limb.get_attribute_or_default_value(attr_name)
    #         LOGGER.info(f"{ind.nt(1)}{attr_name} value: {value}")
    #         kwargs[attr_name] = value
    #     # if missing_attributes:
    #     #     node.set_missing_attributes(missing_attributes)
    #     LOGGER.info(f'Returning kwargs:')
    #     for k, v in kwargs.items():
    #         LOGGER.info(f'{k}: {v}')
    #     return kwargs

    @property
    def current_model(self):
        graph = self.view.current_graph
        return graph.model

    def draw_asset(self, asset):
        """
        Initiates the drawing of given asset limbs starting from its
        root_limb_model.
        """
        graph = self.view.current_graph
        graph.set_read_only(self.read_only)
        graph.initialize()
        self._recursive_draw_limb(graph, asset.model, parent_limb_model=None)

    # Set methods
    # def set_pymel_graph_size(self):
    #     sizes_to_update = self.model.sizes_to_update
    #     LOGGER.debug(f'sizes_to_update: {sizes_to_update}')
    #     for pymel_limb, size in sizes_to_update:
    #         LOGGER.debug('Setting graph_size...')
    #         LOGGER.debug(f'pymel_limb: {pymel_limb}')
    #         LOGGER.debug(f'size: {size}')
    #         pymel_limb.set_locked_attribute(AttributesEnum.GRAPH_SIZE, size)
    #     self.model.clear_sizes_to_update()

    def store_graph_position(self):
        """
        Set the graph_position attribute of any graph_node that is declared
        in the positions_to_update list of the model.
        """
        positions_to_update = self.model.positions_to_update
        LOGGER.debug(f'positions_to_update: {positions_to_update}')
        for node, position in positions_to_update:
            LOGGER.debug('Setting graph_position...')
            limb_model = self.get_limb_model_from_node(node)
            LOGGER.info(f'limb_model: {limb_model}')
            assert isinstance(limb_model, MayaLimbModel), \
                f'Expected a MayaLimbModel, got : {limb_model} of type: ' \
                f'{type(limb_model)}.'
            LOGGER.debug(f'position: {position}')

            limb = MayaLimb(limb_model)
            parent_limb = limb.parent
            parent_limb_model = limb.parent.model
            LOGGER.debug(f'parent_limb_model: {parent_limb_model}')
            if parent_limb_model is None:
                parent_position = (0, 0)
            else:
                # parent_position = parent_limb_model.graph_position.get()
                parent_position = parent_limb.graph_position
            offset = [p - pp for p, pp in zip(position, parent_position)]

            limb_model.set_locked_attribute(AttributesEnum.GRAPH_POSITION,
                                            (0, 0))
            limb_model.set_locked_attribute(AttributesEnum.GRAPH_OFFSET,
                                            offset)

        self.model.clear_positions_to_update()

    # update methods
    def update_current_asset_display(self):
        """
        Update both the asset label and the graph to display the latest
        state of the asset.
        """
        self.view.initialize()
        asset = self.current_asset
        LOGGER.info(f'Current asset is now: {asset.name}')
        # self.view.set_asset_name(asset.name)
        self.draw_asset(asset)

    def fit_view(self):
        """
        Fit the view so that the entire graph is visible.
        """
        self.view.current_graph.fit_view()
        # self.set_mode(self.model.current_root_limb_model_index)

    def select_limb_models_from_graph_nodes(self):
        """
        Select limb_models based on graph_nodes currently selected in the view.
        """
        selected_limb_models = self.get_selected_limb_models()
        LOGGER.info(f'{len(selected_limb_models)} selected_limb_models: '
                    f'{selected_limb_models}')
        self.maya_controller.select_items(selected_limb_models)

    def select_anims_from_graph_nodes(self):
        """
        Select animation controllers based on graph_nodes currently selected in
        the view.
        """
        selected_anims = self.get_selected_anims()
        LOGGER.info(f'{len(selected_anims)} selected_anims: {selected_anims}.')
        self.maya_controller.select_items(selected_anims)

    # create methods
    def create_asset(self):
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        super(_AbstractPymonkViewController, self).create_asset()
        self.update_current_asset_display()

    def rename_asset(self):
        """
        Rename existing asset by setting a new name in the
        'asset_name' attribute of the 'root' LimbLoc instance in the scene.
        :return:
        :rtype:
        """
        super(_AbstractPymonkViewController, self).rename_asset()
        self.update_current_asset_display()

    @undoable
    @notify_user
    def select_and_apply_preset(self):
        """
        Apply an asset preset like biped, quadruped insect or arachnid to the
        current asset.
        """
        super(_AbstractPymonkViewController, self).select_and_apply_preset()
        self.update_current_asset_display()

    @undoable
    @notify_user
    def create_or_rebuild_guides_on_hovered(self):
        """
        Create given limb's guide
        """
        target_limb_models = self.model.limbs.target_limb_models
        for pymel_limb in target_limb_models:
            try:
                self.asset_controller.build_limb_guides(pymel_limb)
                # self.create_limb_guides(pymel_limb)
            except ExistingGuidesError as e:
                # If an ExistingGuidesError occurs, ask user if rebuild is
                # wanted
                dialog = ConfirmDialog(f'{e}.\nWould you like to rebuild them?')
                if dialog.exec_():
                    # If yes, delete guides then run create function
                    self.delete_target_limbs_guides()
                    self.asset_controller.build_limb_guides(pymel_limb)
                else:
                    # Otherwise, raise the error
                    raise e

    @undoable
    @notify_user
    def mirror_limb(self):
        super(_AbstractPymonkViewController, self).mirror_limb()
        self.update_current_asset_display()

    @undoable
    @notify_user
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        :return:
        :rtype:
        """
        super(_AbstractPymonkViewController, self).mirror_asset_limbs()
        self.update_current_asset_display()

    @undoable
    @notify_user
    def delete_asset_limbs(self):
        super(_AbstractPymonkViewController, self).delete_asset_limbs()
        self.update_current_asset_display()

    @undoable
    @notify_user
    def set_follower_limbs(self):
        super(_AbstractPymonkViewController, self).set_follower_limbs()
        self.update_current_asset_display()

    @undoable
    @notify_user
    def mirror_limb_guides(self):
        LOGGER.debug(f'Mirroring {len(self.model.limbs.target_limb_models)} '
                     f'target limb guides...')
        # custom_shapes = self._get_user_custom_shapes()
        custom_shapes = False
        LOGGER.info(f'custom_shapes: {custom_shapes}')
        for target_limb in self.model.limbs.target_limb_models:
            LOGGER.debug(f'{SPACE}- target_limb guides {target_limb}...')
            self.asset_controller.mirror_limb_guides(
                target_limb, custom_shapes=custom_shapes)

    @undoable
    @notify_user
    def mirror_limb_guides_with_custom_shapes(self):
        LOGGER.debug(f'Mirroring {len(self.model.limbs.target_limb_models)} '
                     f'target limb guides...')
        # custom_shapes = self._get_user_custom_shapes()
        custom_shapes = True
        LOGGER.info(f'custom_shapes: {custom_shapes}')
        for target_limb in self.model.limbs.target_limb_models:
            LOGGER.debug(f'{SPACE}- target_limb guides {target_limb}...')
            self.asset_controller.mirror_limb_guides(
                target_limb, custom_shapes=custom_shapes)

    @undoable
    @notify_user
    def mirror_asset_guides(self):
        root = self.root_limb_model
        asset_depth = self.asset_controller.recursive_get_depth(root)
        LOGGER.debug(f'Mirroring {asset_depth} limbs...')
        self.asset_controller.recursive_mirror_limb_guides(
            root, from_side=PymonkEnum.LEFT, mirror_vector=(-1, 1, 1),
            custom_shapes=False)

    @undoable
    @notify_user
    def mirror_asset_guides_with_custom_shapes(self):
        root = self.root_limb_model
        asset_depth = self.asset_controller.recursive_get_depth(root)
        LOGGER.debug(f'Mirroring {asset_depth} limbs...')
        self.asset_controller.recursive_mirror_limb_guides(
            root, from_side=PymonkEnum.LEFT, mirror_vector=(-1, 1, 1),
            custom_shapes=True)

    @undoable
    @notify_user
    def import_asset_structure(self):
        """
        Import Asset Structure from a json file that will replace current
        limbs configuration.
        """
        user_file_path = self._get_asset_structure_export_file_path(load=True)
        LOGGER.info(f'user_file_path: {user_file_path}')
        # write_file(self.get_guides_matrix(), user_file_path)
        asset_structure_dict = get_ordered_dict_from_file(user_file_path)
        self.asset_controller.apply_preset(asset_structure_dict)
        self.update_current_asset_display()

    #               __   __
    # |    |  |\/| |__) /__`
    # |___ |  |  | |__) .__/
    def reparent_limb(self, *args, **kwargs):
        """
        Run reparent_limb method and then update graph view asset display
        :param args:
        :type args:
        :param kwargs:
        :type kwargs:
        """
        super(_AbstractPymonkViewController, self).reparent_limb(*args, **kwargs)
        self.update_current_asset_display()

    @undoable
    @notify_user
    def add_child_limb_on_hovered(self):
        """
        Create a new limb and add it as a child of hovered limb, then update
        graph view asset display.
        """
        super(_AbstractPymonkViewController, self).add_child_limb_on_hovered()
        self.update_current_asset_display()

    @undoable
    @notify_user
    def parent_selected_limbs(self):
        """
        Parent every selected limb to the last limb selected.
        """
        super(_AbstractPymonkViewController, self).parent_selected_limbs()
        self.update_current_asset_display()

    def delete_hovered_limb(self):
        """
        Delete all targeted pymel limbs and update graph view display
        :return:
        :rtype:
        """
        super(_AbstractPymonkViewController, self).delete_target_limb_model()
        self.update_current_asset_display()

    @undoable
    @notify_user
    def set_limb_model_attributes(self, node):
        """
        Display a window to modify settable PymelLimb attributes and update
        graph view asset display.
        """
        limb_model = self.get_limb_model_from_node(node)
        model = self.current_model
        limb_type_dialog = SetParametersDialog()
        limb_type_dialog.set_model(model)
        limb_type_dialog.set_controller(self)
        limb_type_dialog.set_default_values_from_limb_model(limb_model)
        if not limb_type_dialog.exec_():
            raise UserCancelledWarning()

        # pymel_limb.segments.set(self.model_controller.model.user_segments)
        # pymel_limb.ik_fk.set(self.model_controller.model.user_ik_fk)
        # pymel_limb.orient_switch.set(
        #     self.model_controller.model.user_orient_switch)

        limb_model.set_attributes_from_dict(model.user_attributes_dict)
        global_index = limb_model.get_attribute(
            AttributesEnum.GLOBAL_INDEX).get()

        self.asset_controller.rename_existing_pymel_limbs_of_same_type(
            limb_type=limb_model.otherType.get(),
            side=limb_model.get_side_name())

        self.update_current_asset_display()

    def set_mode(self, index):
        mode_label = self.modes[index]
        LOGGER.info(f'Getting {mode_label} mode callback...')
        callback = self.mode_callbacks.get(mode_label)
        LOGGER.info(f'callback: {callback}')
        callback()

    def set_controller(self):
        super(_AbstractPymonkViewController, self).set_controller()
        if self.assets:
            self.update_current_asset_display()

    def hide_item(self, *args, **kwargs):
        try:
            self.maya_controller.hide(*args, **kwargs)
        except Exception as e:
            self.message(str(e))

    def hide_items(self, items, *args, **kwargs):
        for item in items:
            self.hide_item(item, *args, **kwargs)

    def show_item(self, *args, a=True, **kwargs):
        try:
            self.maya_controller.show_hidden(*args, a=a, **kwargs)
        except Exception as e:
            self.message(str(e))

    def set_limbs_mode(self):
        self.message('Limbs mode')
        LOGGER.info(f'self.root_limb_model: {self.root_limb_model}')
        LOGGER.info(f'self.guides_root_grp: {self.guides_root_grp}')
        LOGGER.info(f'self.system_grp: {self.system_grp}')
        self.hide_items((self.guides_root_grp, self.system_grp))
        self.show_item(self.root_limb_model)
        self.maya_controller.set_maya_to_limbs_mode()

    def set_guides_mode(self):
        self.message('Guides mode')
        self.hide_items((self.root_limb_model, self.system_grp))
        self.show_item(self.guides_root_grp)
        self.maya_controller.set_maya_to_guides_mode()

    def set_animation_mode(self):
        self.message('Animation mode')
        self.hide_items((self.guides_root_grp, self.system_grp))
        self.show_item(self.anim_grp)
        self.maya_controller.set_maya_to_animation_mode()

    def set_root_limb_model_index(self, index):
        self.model.set_root_limb_model_index(index)
        self.update_current_asset_display()
