import subprocess
from pathlib import Path
from typing import Tuple, List, Callable

from smks_core.src.exceptions import NoAllSkinSetMembersError

from smks_core.src.logging import LOGGER

from smks_core.src.maya.nodes.xforms.utils import (
    get_height_and_size_from_items)
from smks_core.src.pymonk.limbs.settings.tools import (get_limb_settings_names,
                                                 get_limb_settings)

from smks_core.src.pymonk.asset import Asset
from smks_core.src.pymonk.exceptions.builders import (ExistingModError,
                                                  ExistingRigError)

from smks_core.src.maya.decorators import undoable
from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model_tools import (
    delete_root_limb_models, get_root_limb_models)
from smks_core.src.linguistics.english.morphology.plural import plural

from smks_core.src.python.time import measure_elapsed_time
from supa.lib.py_tools.features.actorize.actorize_dialog import ActorizeDialog

from supa.lib.py_tools.features.pymonk.controller._pymonk_view_anim_controller\
    import _PymonkViewAnimController
from supa.lib.py_tools.features.pymonk.controller.decorators import (
    log_exception, log_time_and_status)
from supa.lib.py_tools.features.pymonk.exceptions import NoAssetError

from supa.lib.py_tools.features.pymonk.view.context_menus.asset_context_menus \
    import AssetEditMenu
from supa.lib.py_tools.features.pymonk.view.context_menus.context_menu import (
    ContextMenu)
from supa.lib.py_tools.features.pymonk.view.context_menus.limb_context_menus \
    import LimbEditMenu

from supa.lib.py_tools.features.pymonk.view.context_menus.\
    selection_context_menu import SelectContextMenu
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import (
    ConfirmDialog)
from supa.lib.py_tools.features.pymonk.view.dialogs.mirror_limbs_dialog\
    import MirrorLimbsDialog
from supa.lib.py_tools.features.pymonk.view.pymonk_view import PymonkView
from supa.lib.py_tools.features.pymonk.view.utils import get_user_confirm
from supa.lib.py_tools.projects.config import get_asset_patch_function
from supa.lib.py_tools.qt.decorators import show_error_dialog
from supa.lib.py_tools.shared_controllers.skin_view_controller import (
    SkinViewController)


class PymonkViewController(_PymonkViewAnimController):
    class ModesEnum:
        LIMBS = 'Limbs'
        GUIDES = 'Guides'
        ANIMS = 'Anims'

    def __init__(self, model, view: ActorizeDialog):
        super().__init__(model, view)
        self._skin_controller = SkinViewController(model, view)

        self.modes = (self.ModesEnum.LIMBS, self.ModesEnum.GUIDES,
                      self.ModesEnum.ANIMS)

        self.mode_callbacks = {self.ModesEnum.LIMBS: self.set_limbs_mode,
                               self.ModesEnum.GUIDES: self.set_guides_mode,
                               self.ModesEnum.ANIMS: self.set_animation_mode}

        self._patch_file = None

        self._signal_to_slot_dict = {
            # view.selected_asset_name_changed: None,
            view.create_asset_clicked: self.create_asset_guides_and_msh_grp,
            view.delete_asset_clicked: self.delete_asset,
            view.rename_asset_clicked: self.rename_asset,

            # ActorizeDialog
            view.actorize_clicked: self.actorize,
            view.create_asset_and_guides_clicked:
                self.create_asset_guides_and_msh_grp,
            view.build_rig_clicked: self.build_asset_rig,
            view.unactorize_clicked: self.unactorize,
        }

    @property
    def skin_controller(self):
        return self._skin_controller

    @property
    def mirror_vector(self) -> Tuple[int, int, int]:
        return -1, 1, 1


    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _get_user_limb_label_input(self) -> str:
        """
        Returns:
            User defined custom limb name.
        """
        return self.view_controller.get_limb_label_from_user()

    def _get_user_limb_type(self) -> str:
        """
        Returns:
            User defined limb type name.
        """
        limb_names = get_limb_settings_names()
        limb_type_menu = SelectContextMenu(limb_names)
        limb_type = self.view.place_and_open_context_menu(limb_type_menu)
        return limb_type

    def _get_context_menu(self) -> ContextMenu:
        """
        Returns (LimbContextMenu, CharacterContextMenu, ContextMenu):
            Either a LimbContextMenu instance, or a AssetContextMenu
            depending on the fact that some graph nodes are hovered or not.
        """
        graph = self.view.current_graph
        model = graph.model
        hovered_graph_nodes = model.hovered_graph_nodes
        LOGGER.info(f'hovered_graph_nodes: {hovered_graph_nodes}')
        if hovered_graph_nodes:
            context_menu = LimbEditMenu()
            context_menu.set_model(model)
        else:
            context_menu = AssetEditMenu()

        context_menu.set_controller(self)
        return context_menu

    @staticmethod
    def _get_user_custom_shapes():
        """
        TODO - Remove? (UNUSED)
        Ask user to choose if custom shapes should be mirrored
        Returns:

        """
        dialog = MirrorLimbsDialog('Would you like to mirror custom shapes or '
                                   'keep circle with radius attribute '
                                   'instead?')
        result = dialog.exec_()
        LOGGER.info(f'result: {result}')
        if result:
            return result

    @staticmethod
    def run_script_from_filepath(script_filepath: Path):
        LOGGER.info(f'Running patch_file from: {script_filepath}.')
        try:
            with open(script_filepath, 'r') as script_file:
                script_content = script_file.read()
                # exec(script_content)
                # Use subprocess to run the script
                subprocess.run(['python', '-c', script_content], check=True)

        except subprocess.CalledProcessError as e:
            LOGGER.error(f"Error executing script '{script_filepath}': {e}")
        except Exception as e:
            LOGGER.error(f"Error reading script '{script_filepath}': {e}")

    def _run_asset_patch(self, project_name: str, asset: Asset) -> bool:
        """

        Args:
            project_name: project name str.
            asset: MayaAsset instance.

        Returns:
            True if a patch has been run, False otherwise.
        """

        self.progress_dialog.start(asset, 1)
        self.log.info('Running asset patch')

        patch = get_asset_patch_function(project_name, asset.name)
        if patch:
            self.log.info(f'Running asset patch function: {patch}')
            patch()
            self.progress_dialog.increment_progress()
            self.log.info(f'Asset Patch has been successfully ran on asset: '
                          f'{asset.name}.')
            return True
        else:
            self.log.warning(f'No Patch could be found from project_name: '
                             f'{project_name}, asset: {asset.name}.')
            return False

    def _restore_skin_weights(self):
        """
        If a non-empty all_skin_set has geometry members, tries to import
        saves skin weights on them.
        """
        scene = self.maya_controller
        all_skin_set_members = scene.all_skin_set_members
        if not all_skin_set_members:
            return

        amount = len(all_skin_set_members)
        self.progress_dialog.start(scene, amount)
        self.log.info(f'Restoring skin weights on {amount} geometries.')
        try:
            scene.import_skin_weight_on_items(all_skin_set_members)
        except Exception as e:
            self.log.warning(str(e))
        finally:
            self.log.info('Successfully restored skin weights.')

    def import_skin_weight_on_selected(self):
        """
        Import skin weights from all the selected deformable items into a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        # self.skin_controller.import_skin_weight_on_selected()
        self.maya_controller.import_skin_weight_on_selected()

    def export_skin_weights_from_selected(self):
        """
        Export skin weights from all the selected deformable items to a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        # self.skin_controller.export_skin_weights_from_selected()
        self.maya_controller.export_skin_weights_from_selected()

    @log_time_and_status
    def _build_asset_rig(self, asset: Asset, rebuild: bool=False,
                         auto_skin=True):
        """
        - Build the rig controllers for every limb of the asset
        - constrain the msh_grp to the fly anim controller (optional).
        (you need to create an asset and build its guides first).
        Args:
            asset: Pymonk MayaAsset instance.
            rebuild: Set to True for rebuild mode.
            auto_skin: Set to True to automatically re apply skin weights on
            geometries members of the all_skin set.
        """
        particle = 're -' if rebuild else ''
        self.close_node_editor()
        # LOGGER.flush_log_file()

        self.progress_dialog.start(asset, asset.size)

        asset.build_all_rig(actorize_msh_grp=self.constraint_msh_grp)

        if auto_skin:
            self._restore_skin_weights()

        project_name = self.pipe_controller.project_name
        self._run_asset_patch(project_name, asset)

        self.set_animation_mode()

    @staticmethod
    def _set_asset_guides_dimensions(asset, height, size):
        fly_guide = asset.root.guides[2]
        fly_guide.ty.set(height * 0.66)

        # adapt size to a joint radius (half diameter) and add 10%
        radius = (size * .5) * 1.1

        for guide_jnt in asset.root.guide_joints:
            guide_jnt.radius.set(radius)

        try:
            LOGGER.info(f'Setting cog base guide position...')
            cog = asset.root.children[0]
            cog_base_guide = cog.guides[0]
            LOGGER.info(f'cog_base_guide: {cog_base_guide}')
            cog_base_guide.ty.set(height * 0.5)
            cog.guide_joints[0].radius.set(radius * 1.1)

        except Exception as e:
            LOGGER.warning(f'{e}')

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

        if not self.create_fly:
            asset.root.segments = 2

        if self.view.create_cog:
            asset.structure.add_child_limb(asset.root,
                                           get_limb_settings('cog'))
        return asset

    def build_all_guides(self, asset, height, size):
        asset.build_all_guides()
        self._set_asset_guides_dimensions(asset, height, size)

    def build_all_mod(self, asset, selected_transforms):
        self._build_asset_mod(asset)
        asset.add_msh_grp_content(selected_transforms)

    def _create_sized_asset_guides_and_msh_grp_from_selection(self):
        """
        Run a half actorize:
        - Ask for an asset name and then use it to create a new Pymonk Asset
        - Build Asset Guides
        - Build Asset Mod (msh_grp only)
        - Parent Selected items to the msh_grp

    Use it if you need:
        - to replace the fly guide
        - to adjust the guide controllers size
    (Don't forget to build the final rig when done)
        """
        selected_transforms = self.maya_controller.selected_transforms
        print(selected_transforms)
        height, size = get_height_and_size_from_items(selected_transforms)
        LOGGER.info(f'height: {height}')
        LOGGER.info(f'size: {size}')

        asset = self.get_initialized_asset()

        steps = [(self.build_all_guides, (asset, height, size)),
                 (self.build_all_mod, (asset, selected_transforms))]
        depth = len(steps)
        self.progress_dialog.start(asset.root.progress, depth)

        for i, (step, args )in enumerate(steps):
            step(*args)

        return asset

    @measure_elapsed_time
    @undoable
    def _build_or_rebuild_asset_rig(self, asset):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        try:
            self._build_asset_rig(asset=asset)
        except ExistingRigError as e:
            rebuild = get_user_confirm(f'{e}\nWould you like to rebuild them?')
            if rebuild:
                self._backup_skin_weights()
                self._delete_asset_rig(asset)
                self._build_asset_rig(asset, rebuild=True)
            else:
                self.report.print_final_report()
                raise e

    @measure_elapsed_time
    @undoable
    @show_error_dialog
    def _build_or_rebuild_asset_mod(self, asset):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        try:
            self._build_asset_mod(asset=asset)
        except ExistingModError as e:
            rebuild = get_user_confirm(f'{e}\nWould you like to rebuild them?')
            if rebuild:
                self._delete_asset_mod(asset=asset)
                self._build_asset_mod(asset=asset, rebuild=True)
            else:
                self.report.print_final_report()
                raise e

    @undoable
    @show_error_dialog
    def actorize(self):
        """
        Run a complete actorize:
        - Ask for an asset name and then use it to create a new Pymonk Asset
        - Build Asset Guides
        - Build Asset Mod (creates msh_grp only)
        - Parent Selected items to the msh_grp
        - Build the rig controllers for every limb of the asset
        """
        self.show_progress_dialog('actorize')
        LOGGER.info(f'self.handler.dialog: {self.handler.dialog}')
        self.log.info('Actorizing asset')
        self._create_sized_asset_guides_and_msh_grp_from_selection()
        self._build_asset_rig(asset=self.asset)

    @undoable
    @show_error_dialog
    def build_asset_rig(self, rebuild=False):
        """
        - Build the rig controllers for every limb of the asset
        - constrain the msh_grp to the fly anim controller (optional).
    (you need to create an asset and build its guides first).
        """
        self._build_asset_rig(self.asset, rebuild=rebuild)

    @measure_elapsed_time
    @undoable
    def build_or_rebuild_asset_rig(self):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        self._build_or_rebuild_asset_rig(asset=self.asset)

    @measure_elapsed_time
    @undoable
    @show_error_dialog
    def build_or_rebuild_asset_mod(self):
        """
        Create or rebuild asset mod for every limb of the asset.
        """
        self._build_or_rebuild_asset_mod(asset=self.asset)

    @measure_elapsed_time
    @log_time_and_status
    def _backup_skin_weights(self):
        """
        Save skin weights from every geometry that is a member of the
        all_skin_set.
        """
        amount = len(self.skin_controller.all_skin_set_members)
        self.progress_dialog.start(self.skin_controller, amount)
        self.log.debug(f'all_skin_set has: {amount} member geometries.')
        try:
            self.skin_controller.export_all_skin_set_members_skin_weights()
            self.log.info('Successfully exported skin weights.')
        except NoAllSkinSetMembersError as e:
            self.log.warning(str(e))

    @measure_elapsed_time
    @show_error_dialog
    def delete_asset_rig(self):
        """
        Delete the rig for every limb of the asset
        """
        dialog = ConfirmDialog('Do you really want to delete the entire rig?')
        if dialog.exec_():
            self.show_progress_dialog('delete_asset_rig')
            self._backup_skin_weights()
            self._delete_asset_rig(self.asset)

    @measure_elapsed_time
    def _delete_asset_rig(self, asset: Asset):
        """
        Delete the rig for every limb of the asset
        """
        self.progress_dialog.start(asset, asset.size)
        self.log.info('Deleting asset rig')
        asset.delete_all_rig()
        self.log.info('Asset Rig has been successfully deleted.')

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
        self.delete_asset_limbs()

    def set_view_title_from_root_limb_model_index(self, index):
        """TODO - Remove"""
        raise DeprecationWarning('Deprecated method')
    #     # if not self.asset_namespaces:
    #     #     return
    #     # asset_namespace = self.asset_namespaces[index]
    #     # # self.view.setWindowTitle(asset_namespace)
    #     # self.set_view_title(asset_namespace)
    #     pass

    def set_view_title(self, text: str):
        self.view.setWindowTitle(text)

    @undoable
    @show_error_dialog
    @log_exception
    @log_time_and_status
    def create_asset_guides_and_msh_grp(self):
        """
        Run a half actorize:
        - Ask for an asset name and then use it to create a new Pymonk Asset
        - Build Asset Guides
        - Build Asset Mod (msh_grp only)
        - Parent Selected items to the msh_grp

        Use it if you need:
            - to replace the fly guide
            - to adjust the guide controllers size
        (Don't forget to build the final rig when done)
        """
        self.show_progress_dialog()
        self._create_sized_asset_guides_and_msh_grp_from_selection()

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
            self.log.warning(cancel_message)
            self.message(cancel_message)
            return

        post_amount = delete_root_limb_models()
        self.log.info(f'Deleted: {post_amount}/{amount} asset{plural(amount)}.')

    def set_mode(self, index):
        mode_label = self.modes[index]
        callback = self.mode_callbacks.get(mode_label)
        callback()

    def set_limbs_mode(self):
        """Set limb mode."""
        self.message('Limbs mode')
        self.asset.set_limbs_mode()
        # self.maya_controller.set_maya_to_limbs_mode()

    def set_guides_mode(self):
        """Show Guides and Hide limbs, system and anim groups."""
        self.message('Guides mode')
        self.asset.set_guides_mode()
        # self.maya_controller.set_maya_to_guides_mode()

    def set_animation_mode(self):
        """
        Show Animation Controllers and Hide limbs, system and guides.
        """
        self.message('Animation mode')
        self.asset.set_animation_mode()
        # self.maya_controller.set_maya_to_animation_mode()

    @undoable
    @show_error_dialog
    def mirror_limb_guides(self):
        for target_limb in self.model.limbs.target_limbs:
            target_limb.mirror_guides(from_side=self.from_side,
                                      mirror_vector=self.mirror_vector,
                                      custom_shapes=False)
            # self.asset_controller.mirror_limb_guides(target_limb,
            #                                          custom_shapes=False)

    @undoable
    @show_error_dialog
    def mirror_limb_guides_with_custom_shapes(self):
        for target_limb in self.model.limbs.target_limbs:
            target_limb.mirror_guides(from_side=self.from_side,
                                      mirror_vector=self.mirror_vector,
                                      custom_shapes=True)
            # self.asset_controller.mirror_limb_guides(target_limb,
            #                                          custom_shapes=True)

    @undoable
    @show_error_dialog
    def mirror_asset_guides(self):
        asset = self.asset
        self.progress_dialog.start(asset, asset.size)
        asset.mirror_all_guides(from_side=self.from_side,
                                mirror_vector=self.mirror_vector,
                                custom_shapes=False)
        self.log.info('Asset Guides have been successfully mirrored.')
        # root = self.root_limb_model
        # self.asset_controller.recursive_mirror_limb_guides(
        #     root, from_side=SupaSide.LEFT, mirror_vector=(-1, 1, 1),
        #     custom_shapes=False)

    @undoable
    @show_error_dialog
    def mirror_asset_guides_with_custom_shapes(self):
        asset = self.asset
        self.progress_dialog.start(asset, asset.size)
        asset.mirror_all_guides(from_side=self.from_side,
                                mirror_vector=self.mirror_vector,
                                custom_shapes=True)
        self.log.info('Asset Guides have been successfully mirrored.')
        # root = self.root_limb_model
        # self.asset_controller.recursive_mirror_limb_guides(
        #     root, from_side=SupaSide.LEFT, mirror_vector=(-1, 1, 1),
        #     custom_shapes=True)


    def get_asset_edit_action_settings(self) -> List[Tuple[Callable, str]]:
        return [(self.rename_asset, 'set_value'),
                (self.select_and_apply_preset, 'preset'),
                (self.mirror_asset_limbs, 'mirror_asset_limbs'),
                (self.delete_asset_limbs, 'delete'),
                ('Guides', 'asset_guides'),
                (self.build_or_rebuild_asset_guides, 'asset_guides'),
                (self.mirror_asset_guides, 'mirror_asset_guides'),
                (self.mirror_asset_guides_with_custom_shapes,
                 'mirror_asset_guides_with_custom_shapes'),
                (self.delete_asset_guides, 'delete'),
                ('Mod', 'eye'),
                (self.build_or_rebuild_asset_mod, 'eye'),
                (self.delete_asset_mod, 'delete'),
                ('Rig', 'rig'),
                (self.build_or_rebuild_asset_rig, 'rig'),
                (self.delete_asset_rig, 'delete'),
                ]

    def get_limb_edit_action_settings(self) -> List[Tuple[Callable, str]]:
        return [(self.add_child_limb_on_selected, 'add'),
                (self.parent_selected_limbs, 'parent'),
                (self.set_follower_limbs, 'follower'),
                (self.add_limb_geometries_on_selected, 'geometries'),
                (self.remove_limb_geometries_from_selected, 'geometries'),
                # (self.controller.mirror_limb, 'mirror_limb'),
                (self.delete_selected_limbs, 'delete'),
                ('Guides', 'asset_guides'),
                (self.create_or_rebuild_guides_on_selected, 'add'),
                (self.mirror_limb_guides, 'mirror_limb_guides'),
                (self.mirror_limb_guides_with_custom_shapes,
                 'mirror_limb_guides_with_custom_shapes'),
                (self.delete_target_limbs_guides, 'delete'),
                ('Mod', 'eye'),
                (self.create_limb_mod, 'eye'),
                ('Rig', 'rig'),
                (self.build_limb_rig, 'add'),
                (self.connect_selected_anims_as_fk, 'fk'),
                (self.connect_selected_anims_as_ik, 'ik'),
                (self.connect_selected_anims_as_leader, 'leader'),
                (self.connect_selected_anims_as_follower, 'follower'),
                (self.reset_connected_fk_anims, 'fk'),
                (self.reset_connected_ik_anims, 'fk'),
                (self.reset_connected_leader_anims, 'leader'),
                (self.reset_connected_follower_anims, 'follower'),
                (self.delete_selected_limbs_rig, 'delete'),
                ]

    def get_asset_animate_action_settings(self) -> tuple:
        return ((self.select_all, 'select'),
                (self.reset_all, 'reset'))
