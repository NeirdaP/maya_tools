import subprocess

from smks_core.exceptions import NoAllSkinSetMembersError
from smks_core.logging import LOGGER
from smks_core.logging.report import Report

from smks_core.maya.bounding_boxes import (get_max_bounding_size,
                                           get_items_bounding_box,
                                           get_dimensions_from_b_box, )
from smks_core.pymonk.assets.maya_asset import MayaAsset
from smks_core.pymonk.exceptions import ExistingRigError, ExistingModError

from smks_core.maya.decorators import undoable
from smks_core.maya.hierarchy import get_transforms_recursive

from smks_core.pymonk.assets.asset_structures import AssetStructures
from smks_core.pymonk.limbs.settings import LimbSettingsManager
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.python.time import measure_elapsed_time

from supa.lib.py_tools.features.pymonk.controller._pymonk_view_anim_controller \
    import _PymonkViewAnimController

from supa.lib.py_tools.features.pymonk.view.context_menus.asset_context_menus \
    import AssetEditMenu
from supa.lib.py_tools.features.pymonk.view.context_menus.limb_context_menus \
    import LimbEditMenu

from supa.lib.py_tools.features.pymonk.view.context_menus.\
    selection_context_menu import SelectContextMenu
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import \
    ConfirmDialog
from supa.lib.py_tools.features.pymonk.view.dialogs.mirror_limbs_dialog\
    import MirrorLimbsDialog
from supa.lib.py_tools.projects.config import get_asset_patch_function
from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.shared_controllers.skin_view_controller import (
    SkinViewController)


class PymonkViewController(_PymonkViewAnimController):
    class ModesEnum:
        LIMBS = 'Limbs'
        GUIDES = 'Guides'
        ANIMS = 'Anims'

    def __init__(self, model, view):
        super().__init__(model, view)
        self._skin_controller = SkinViewController(model, view)

        self.modes = (self.ModesEnum.LIMBS, self.ModesEnum.GUIDES,
                      self.ModesEnum.ANIMS)

        self.mode_callbacks = {self.ModesEnum.LIMBS: self.set_limbs_mode,
                               self.ModesEnum.GUIDES: self.set_guides_mode,
                               self.ModesEnum.ANIMS: self.set_animation_mode}

        self._patch_file = None

    @property
    def skin_controller(self):
        return self._skin_controller

    @property
    def mirror_vector(self):
        return -1, 1, 1

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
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

    def _get_user_asset_structure(self):
        """
        Ask user to select an asset_structure
        :return: selected asset_structure
        :rtype: AssetStructure
        """
        asset_structures = AssetStructures()
        # dialog = SelectListDialog(asset_structures.names())
        # dialog.exec_()
        asset_structure_menu = SelectContextMenu(asset_structures.names(),
                                                 color=PymonkEnum.YELLOW)
        asset_structure_menu.set_controller(self)
        selected_asset_structure_name = self.view.place_and_open_context_menu(
                asset_structure_menu)
        asset_structure = AssetStructures.get_from_name(
                selected_asset_structure_name)
        return asset_structure

    def _get_context_menu(self):
        """
        :return: Either a LimbContextMenu instance, or a AssetContextMenu
        depending on the fact that some graph nodes are hovered or not.
        :rtype: LimbContextMenu or CharacterContextMenu (ContextMenu)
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
        UNUSED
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

    @staticmethod
    def run_script_from_filepath(script_filepath):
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

    def _run_asset_patch(self, project_name: str, asset: MayaAsset) -> bool:
        """

        Args:
            project_name: project name str.
            asset: MayaAsset instance.

        Returns:
            True if a patch has been run, False otherwise.
        """

        self.job.start_progress(asset, 1, status='Running asset '
                                                             'patch')

        patch = get_asset_patch_function(project_name, asset.name)
        if patch:
            LOGGER.info(f'A patch function has been found: {patch}.')
            LOGGER.info('Running patch_function...')
            patch()
            self.job.increment_progress()
            message = (f'Asset Patch has been successfully ran on asset: '
                       f'{asset.name}.')
        else:
            message = (f'No Patch could be found from project_name: '
                       f'{project_name}, asset: {asset.name}.')
            LOGGER.info(message)
        self.job.end_progress(message)

    def _restore_skin_weights(self, asset: MayaAsset):
        """
        If a non-empty all_skin_set has geometry members, tries to import
        saves skin weights on them.
        Args:
            asset: maya asset instance.
        """
        scene = self.maya_controller
        all_skin_set_members = scene.all_skin_set_members
        if not all_skin_set_members:
            return

        amount = len(all_skin_set_members)
        self.job.start_progress(
                scene, amount, status=f'Restoring skin weights on {amount} '
                                      f'geometries.')
        # scene.add_handler(self.job.increment_progress)
        try:
            scene.import_skin_weight_on_items(all_skin_set_members)
        except Exception as e:
            LOGGER.warning(str(e))
        finally:
            self.job.end_progress('Successfully restored skin weights.')

    def _build_asset_rig(self, asset: MayaAsset, rebuild: bool=False,
                         auto_skin=True):
        """
        - Build the rig controllers for every limb of the asset
        - constrain the msh_grp to the fly anim controller (optional).
        (you need to create an asset and build its guides first).
        """
        particle = 're -' if rebuild else ''
        self.maya_controller.close_node_editor()
        # LOGGER.flush_log_file()

        self.job.init('Build_asset_rig')

        self.job.start_progress(asset, asset.size,
                                status='Building asset rig')

        asset.build_all_rig(actorize_msh_grp=self.constraint_msh_grp)

        self.job.end_progress('Asset Rig has been successfully '
                                          f'{particle}built.')

        if auto_skin:
            self._restore_skin_weights(asset)

        project_name = self.pipe_controller.project_name
        self._run_asset_patch(project_name, asset)

        self.set_animation_mode()
        self.job.end()

    def _create_asset_guides_and_msh_grp(self):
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
        LOGGER.info(f'test1 - selected_transforms: {selected_transforms}')
        items_recursive = get_transforms_recursive(tuple(selected_transforms))
        bbox = get_items_bounding_box(tuple(items_recursive))
        dimensions = get_dimensions_from_b_box(tuple(bbox))
        height = bbox[4]  ## max Y
        ground_dimensions = dimensions[0], dimensions[2]
        size = get_max_bounding_size(ground_dimensions)
        LOGGER.info(f'test2 - selected_transforms: {selected_transforms}')

        self._create_asset()
        # self.build_asset_guides()
        asset = self.asset
        if not self.create_fly:
            asset.segments = 2
            LOGGER.info(f'asset.segments: {asset.segments}')
            assert asset.segments == 2, (f'Expected segments == 2, '
                                         f'got: {asset.segments}')
        asset.build_all_guides()
        fly_guide = asset.guides[2]
        fly_guide.ty.set(height * 0.66)
        for guide_jnt in asset.guide_joints:
            # adapt size to a joint radius (half diameter) and add 10%
            radius = (size * .5) * 1.1
            guide_jnt.radius.set(radius)

        self._build_asset_mod(asset)
        asset.add_msh_grp_content(selected_transforms)

        return asset

    @measure_elapsed_time
    @undoable
    @notify_user
    def _build_or_rebuild_asset_rig(self, asset):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        try:
            self._build_asset_rig(asset=asset)
        except ExistingRigError as e:
            rebuild = self._get_user_confirm(f'{e}.\nWould you like to '
                                             f'rebuild them?')
            if rebuild:
                self._backup_skin_weights(asset)
                self._delete_asset_rig(asset)
                self._build_asset_rig(asset, rebuild=True)
            else:
                self.report.print_final_report()
                raise e

    @measure_elapsed_time
    @undoable
    @notify_user
    def _build_or_rebuild_asset_mod(self, asset):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        try:
            self._build_asset_mod(asset=asset)
        except ExistingModError as e:
            rebuild = self._get_user_confirm(f'{e}.\nWould you like to rebuild '
                                             f'them?')
            if rebuild:
                self._delete_asset_mod(asset=asset)
                self._build_asset_mod(asset=asset, rebuild=True)
            else:
                self.report.print_final_report()
                raise e

    @undoable
    @notify_user
    def actorize(self):
        """
        Run a complete actorize:
        - Ask for an asset name and then use it to create a new Pymonk Asset
        - Build Asset Guides
        - Build Asset Mod (creates msh_grp only)
        - Parent Selected items to the msh_grp
        - Build the rig controllers for every limb of the asset
        """
        self.job.init('actorize')
        self._create_asset_guides_and_msh_grp()
        self._build_asset_rig(asset=self.asset)
        self.job.end()

    @undoable
    @notify_user
    def build_asset_rig(self, rebuild=False):
        """
        - Build the rig controllers for every limb of the asset
        - constrain the msh_grp to the fly anim controller (optional).
    (you need to create an asset and build its guides first).
        """
        self._build_asset_rig(self.asset, rebuild=rebuild)

    @measure_elapsed_time
    @undoable
    @notify_user
    def build_or_rebuild_asset_rig(self):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        self._build_or_rebuild_asset_rig(asset=self.asset)

    @measure_elapsed_time
    @undoable
    @notify_user
    def build_or_rebuild_asset_mod(self):
        """
        Create or rebuild asset mod for every limb of the asset.
        """
        self._build_or_rebuild_asset_mod(asset=self.asset)

    @measure_elapsed_time
    def _backup_skin_weights(self, asset: MayaAsset):
        """
        Save skin weights from every geometry that is a member of the
        all_skin_set.
        """
        start = 'Exporting skin weights for all_skin_set member geometries.'
        end = 'Skin Weight successfully exported.'
        self.job.start_progress(asset, asset.size, status=start)
        try:
            self.skin_controller.add_handler(self.job.increment_progress)
            self.skin_controller.export_all_skin_set_members_skin_weights()
        except NoAllSkinSetMembersError as e:
            end = str(e)
            LOGGER.warning(end)
        finally:
            self.job.end_progress(end)

    @measure_elapsed_time
    @notify_user
    def delete_asset_rig(self):
        """
        Delete the rig for every limb of the asset
        """
        dialog = ConfirmDialog('Do you really want to delete the entire rig?')
        if dialog.exec_():
            self.job.init('delete_asset_rig')
            self._backup_skin_weights(asset=self.asset)
            self._delete_asset_rig(asset=self.asset)
            self.job.end()

    @measure_elapsed_time
    def _delete_asset_rig(self, asset: MayaAsset):
        """
        Delete the rig for every limb of the asset
        """
        self.job.start_progress(asset, asset.size,
                                status='Deleting asset rig')
        asset.delete_all_rig()
        self.job.end_progress('Asset Rig has been successfully '
                                          'deleted.')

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
        try:
            asset_namespace = self.asset_namespaces[index]
            LOGGER.info(f'asset_namespace: {asset_namespace}')
            self.view.setWindowTitle(asset_namespace)
        except IndexError as e:
            LOGGER.warning(str(e))

    def set_root_limb_model_index(self, index):
        self.model.set_root_limb_model_index(index)
        self.set_view_title_from_root_limb_model_index(index)

    @undoable
    @notify_user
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
        self.job.init('create_asset_guides_and_msh_grp ')
        self._create_asset_guides_and_msh_grp()
        self.job.end()

    def set_mode(self, index):
        mode_label = self.modes[index]
        callback = self.mode_callbacks.get(mode_label)
        callback()

    def set_limbs_mode(self):
        self.message('Limbs mode')
        self.asset.set_limbs_mode()
        # self.maya_controller.set_maya_to_limbs_mode()

    def set_guides_mode(self):
        self.message('Guides mode')
        self.asset.set_guides_mode()
        # self.maya_controller.set_maya_to_guides_mode()

    def set_animation_mode(self):
        self.message('Animation mode')
        self.asset.set_animation_mode()
        # self.maya_controller.set_maya_to_animation_mode()

    @undoable
    @notify_user
    def mirror_limb_guides(self):
        for target_limb in self.model.limbs.target_limbs:
            target_limb.mirror_guides(from_side=self.from_side,
                                      mirror_vector=self.mirror_vector,
                                      custom_shapes=False,
                                      recursive=True)
            # self.asset_controller.mirror_limb_guides(target_limb,
            #                                          custom_shapes=False)

    @undoable
    @notify_user
    def mirror_limb_guides_with_custom_shapes(self):
        for target_limb in self.model.limbs.target_limbs:
            target_limb.mirror_guides(from_side=self.from_side,
                                      mirror_vector=self.mirror_vector,
                                      custom_shapes=True,
                                      recursive=False)
            # self.asset_controller.mirror_limb_guides(target_limb,
            #                                          custom_shapes=True)

    @undoable
    @notify_user
    def mirror_asset_guides(self):
        asset = self.asset
        self.job.start_progress(asset, asset.size)
        asset.mirror_all_guides(from_side=self.from_side,
                                mirror_vector=self.mirror_vector,
                                custom_shapes=False)
        self.job.end_progress('Asset Guides have been '
                                          'successfully mirrored.')
        # root = self.root_limb_model
        # self.asset_controller.recursive_mirror_limb_guides(
        #     root, from_side=PymonkEnum.LEFT, mirror_vector=(-1, 1, 1),
        #     custom_shapes=False)

    @undoable
    @notify_user
    def mirror_asset_guides_with_custom_shapes(self):
        asset = self.asset
        self.job.start_progress(asset, asset.size)
        asset.mirror_all_guides(from_side=self.from_side,
                                mirror_vector=self.mirror_vector,
                                custom_shapes=True)
        self.job.end_progress('Asset Guides have been '
                                          'successfully mirrored.')
        # root = self.root_limb_model
        # self.asset_controller.recursive_mirror_limb_guides(
        #     root, from_side=PymonkEnum.LEFT, mirror_vector=(-1, 1, 1),
        #     custom_shapes=True)


    def get_asset_edit_action_settings(self) -> tuple:
        return ((self.rename_asset, 'set_value'),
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
                )

    def get_limb_edit_action_settings(self) -> tuple:
        return ((self.add_child_limb_on_selected, 'add'),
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
                )

    def get_asset_animate_action_settings(self) -> tuple:
        return ((self.select_all, 'select'),
                (self.reset_all, 'reset'))
