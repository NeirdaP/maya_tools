from smks_core.src.exceptions import NoAllSkinSetMembersError

from smks_core.src.logging import LOGGER
from smks_core.src.logging.report import Report
from smks_core.src.maya.facades.maya_scene_facade import MayaSceneFacade
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.maya.facades.rigging_facade import MayaRiggingFacade
from smks_core.src.maya.facades.skinning_facade import SkinningFacade

from smks_core.src.maya.nodes.xforms.utils import (
    get_height_and_size_from_items)
from smks_core.src.pymonk.api.facades.assets_facade import AssetsFacade
from smks_core.src.pymonk.core.limbs.settings.tools import get_limb_settings

from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.pymonk.core.exceptions.builders import (ExistingModError,
                                                           ExistingRigError)

from smks_core.src.maya.decorators import undoable

from smks_core.src.linguistics.english.morphology.plural import plural
from smks_core.src.pymonk.core.maya.maya_assets.maya_asset_tools import \
    create_maya_asset
from smks_core.src.pymonk.core.maya.maya_limb_models.utils import (
    get_root_limb_models, delete_root_limb_models)
from smks_core.src.python.observer_pattern import connect_signals_to_slots

from smks_core.src.python.time import measure_elapsed_time
from smks_core.src.qt.dialogs.confirm_dialog import ConfirmDialog
from smks_core.src.qt.utils import get_user_confirm
from supa.lib.py_tools.features.actorize.actorize_dialog import ActorizeDialog

from supa.lib.py_tools.features.pymonk.controllers.view_controllers.\
    _pymonk_view_anim_facade import _PymonkViewAnimFacade
from supa.lib.py_tools.features.pymonk.controllers._decorators import (
    log_exception, log_time_and_status)
from supa.lib.py_tools.features.pymonk.controllers.view_controllers.\
    logger import PymonkLogger
from supa.lib.py_tools.features.pymonk.controllers.view_controllers.\
    pymonk_view_asset_controller import PymonkViewAssetController
from supa.lib.py_tools.features.pymonk.facades.pymonk_view_guides_facade\
    import PymonkViewGuidesFacade
from supa.lib.py_tools.features.pymonk.controllers.view_controllers.\
    _pymonk_view_mod_controller import _PymonkViewModWrapper
from supa.lib.py_tools.features.pymonk.exceptions import NoAssetError
from supa.lib.py_tools.features.pymonk.models.pymonk_editable_model import \
    PymonkEditableModel
from supa.lib.py_tools.features.pymonk.views.utils import get_asset_name

from supa.lib.py_tools.projects.config import get_asset_patch_function
from smks_core.src.qt.decorators import show_error_dialog
from supa.lib.py_tools.shared_controllers.skin_view_controller import (
    SkinViewController)


class PymonkViewController:
    """
    Concern: Handling the glue betweem a simple view (Anim Tools/Actorize
    Dialog) and the Model
    """
    class ModesEnum:
        LIMBS = 'Limbs'
        GUIDES = 'Guides'
        ANIMS = 'Anims'

    def __init__(self, model: PymonkEditableModel, view: ActorizeDialog,
                 logger: PymonkLogger):
        self._model = model
        self._view = view

        self._logging = logger
        # self._logging.set_dialog(view.progress_dialog)  # done in Main Ctrl

        # Controllers
        self._skin_controller = SkinViewController(model.skin, view)
        self._asset_controller = PymonkViewAssetController(view, logger)

        # Facades
        self._assets_facade = AssetsFacade()
        self._maya_scene = MayaSceneFacade()
        self._maya_view = MayaViewFacade()
        self._skinning_facade = SkinningFacade()
        self._rigging_facade = MayaRiggingFacade()

        # Services
        self._report = Report('Auto-rig', item_type='limb')

        # Wrappers
        self._mod = _PymonkViewModWrapper()  # unused
        self._guides = PymonkViewGuidesFacade()  # unused
        self._anim = _PymonkViewAnimFacade()  # unused

        self.modes = (self.ModesEnum.LIMBS, self.ModesEnum.GUIDES,
                      self.ModesEnum.ANIMS)

        self.mode_callbacks = {self.ModesEnum.LIMBS: self.set_limbs_mode,
                               self.ModesEnum.GUIDES: self.set_guides_mode,
                               self.ModesEnum.ANIMS: self.set_animation_mode}

        self._signal_to_slot_dict = {
            # view.selected_asset_name_changed: None,
            view.create_asset_clicked: self.create_asset_guides_and_msh_grp,
            view.delete_asset_clicked: self.delete_asset,
            view.rename_asset_clicked: self._asset_controller.rename_asset,

            view.constraint_msh_grp_changed: model.set_constraint_msh_grp,
            view.create_fly_changed: model.set_create_fly,
            view.create_cog_changed: model.set_create_cog,

            # ActorizeDialog
            view.actorize_clicked: self.actorize,
            view.create_asset_and_guides_clicked:
                self.create_asset_guides_and_msh_grp,
            view.build_rig_clicked: self.build_asset_rig,
            view.unactorize_clicked: self.unactorize,
        }

    @property
    def signal_to_slot_dict(self):
        return self._signal_to_slot_dict

    @property
    def skin_controller(self):
        return self._skin_controller

    @property
    def _log(self):
        return self._logging.log

    @property
    def asset(self):
        return self._assets_facade.asset

    @property
    def selected_transforms(self):
        return self._maya_scene.selected_transforms
    # endregion

    # region Static Methods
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
    # endregion

    # region Public Methods
    def show_view(self):
        self._view.show()

    def initialize(self):
        # self.view.set_controller(self)
        connect_signals_to_slots(self._signal_to_slot_dict)
        self.show_view()

    def show_progress_dialog(self, title: str=None):
        if title:
            self._log.info(f'\n{title}')
        self._view.show_progress_dialog()

    def rename_asset(self):
        """
        Rename existing asset by setting a new name in the
        'asset_name' attribute of the 'root' LimbLoc instance in the scene.
        """
        self._asset_controller.rename_asset()

    def select_and_apply_preset(self):
        """
        Apply an asset preset like biped, quadruped insect or arachnid to the
        current asset.
        """
        self._asset_controller.select_and_apply_preset()

    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        """
        self._asset_controller.mirror_asset_limbs()

    def import_asset_structure(self, asset):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        self._asset_controller.import_asset_structure(asset)

    def import_skin_weight_on_selected(self):
        """
        Import skin weights from all the selected deformable items into a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically
        ignored.
        """
        # self.skin_controller.import_skin_weight_on_selected()
        self._rigging_facade.import_skin_weight_on_selected()

    def export_skin_weights_from_selected(self):
        """
        Export skin weights from all the selected deformable items to a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically
        ignored.
        """
        # self.skin_controller.export_skin_weights_from_selected()
        self._rigging_facade.export_skin_weights_from_selected()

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
        self._log.info('Actorizing asset')
        self._create_sized_asset_guides_and_msh_grp_from_selection()
        self._build_asset_rig(asset=self.asset)

    @undoable
    @show_error_dialog
    def build_asset_rig(self, asset, rebuild=False):
        """
        - Build the rig controllers for every limb of the asset
        - constrain the msh_grp to the fly anim controller (optional).
    (you need to create an asset and build its guides first).
        """
        self._build_asset_rig(asset, rebuild=rebuild)

    @undoable
    @show_error_dialog
    def build_rig(self, rebuild=False):
        """
        - Build the rig controllers for every limb of the asset
        - constrain the msh_grp to the fly anim controller (optional).
    (you need to create an asset and build its guides first).
        """
        self._build_asset_rig(self.asset, rebuild=rebuild)

    @measure_elapsed_time
    @undoable
    def build_or_rebuild_asset_rig(self, asset):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        self._build_or_rebuild_asset_rig(asset)

    def build_or_rebuild_rig(self):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        self.build_or_rebuild_asset_rig(self.asset)

    @measure_elapsed_time
    @undoable
    @show_error_dialog
    def build_or_rebuild_asset_mod(self):
        """
        Create or rebuild asset mod for every limb of the asset.
        """
        self._build_or_rebuild_asset_mod(asset=self.asset)

    @undoable
    @show_error_dialog
    @log_time_and_status
    def create_asset(self):
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order models to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        self.show_progress_dialog()
        self._maya_scene.clear_selection()
        name = self._get_user_name_input()
        nc = self._model.ui_naming_convention_name
        return create_maya_asset(name=name, naming_convention_name=nc)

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

        if not self._model.create_fly:
            asset.root.segments = 2

        if self._model.create_cog:
            asset.structure.add_child_limb(asset.root,
                                           get_limb_settings('cog'))
        return asset

    def build_all_guides(self, asset, height, size):
        asset.build_all_guides()
        self._set_asset_guides_dimensions(asset, height, size)

    def build_all_mod(self, asset, selected_transforms):
        self._build_asset_mod(asset)
        asset.add_msh_grp_content(selected_transforms)

    def unactorize_msh_grp(self):
        self.asset.build_all_rig()
        for builder in self.rig_builders:
            if hasattr(builder, 'actorize_msh_grp'):
                builder.unactorize_msh_grp()

    def unactorize(self):
        """
        Remove all controllers, guides, mod and limbs that had previously
        been generated by the Pymonk for the scene's Asset (if any limbs are
        found).
        """
        asset = self.asset
        if not asset:
            self._maya_view.message('No asset could be found in the scene.')
            return
        self.unactorize_msh_grp()
        self.delete_asset_limbs(asset=self.asset)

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
        self._view.setWindowTitle(text)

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
            self._log.warning(cancel_message)
            self._maya_view.message(cancel_message)
            return

        post_amount = delete_root_limb_models()
        self._log.info(f'Deleted: {post_amount}/{amount} asse'
                       f't{plural(amount)}.')

    def set_mode(self, index):
        mode_label = self.modes[index]
        callback = self.mode_callbacks.get(mode_label)
        callback()

    def set_limbs_mode(self):
        """Set limb mode."""
        self._maya_view.message('Limbs mode')
        self.asset.set_limbs_mode()
        # self.maya_controller.set_maya_to_limbs_mode()

    def set_guides_mode(self):
        """Show Guides and Hide limbs, system and anim groups."""
        self._maya_view.message('Guides mode')
        self.asset.set_guides_mode()
        # self.maya_controller.set_maya_to_guides_mode()

    def set_animation_mode(self):
        """
        Show Animation Controllers and Hide limbs, system and guides.
        """
        self._maya_view.message('Animation mode')
        self.asset.set_animation_mode()
        # self.maya_controller.set_maya_to_animation_mode()

    @undoable
    @show_error_dialog
    def mirror_limb_guides_with_custom_shapes(self):
        for target_limb in self._model.limbs.target_limbs:
            target_limb.mirror_guides(from_side=self._model.from_side,
                                      mirror_vector=self._model.mirror_vector,
                                      custom_shapes=True)
            # self.asset_controller.mirror_limb_guides(target_limb,
            #                                          custom_shapes=True)

    @undoable
    @show_error_dialog
    def mirror_asset_guides(self):
        asset = self.asset
        self._view.progress_dialog.start(asset, asset.size)
        asset.mirror_all_guides(from_side=self._model.from_side,
                                mirror_vector=self._model.mirror_vector,
                                custom_shapes=False)
        self._log.info('Asset Guides have been successfully mirrored.')
        # root = self.root_limb_model
        # self.asset_controller.recursive_mirror_limb_guides(
        #     root, from_side=SupaSide.LEFT, mirror_vector=(-1, 1, 1),
        #     custom_shapes=False)

    @undoable
    @show_error_dialog
    def mirror_asset_guides_with_custom_shapes(self):
        asset = self.asset
        self._view.progress_dialog.start(asset, asset.size)
        asset.mirror_all_guides(from_side=self._model.from_side,
                                mirror_vector=self._model.mirror_vector,
                                custom_shapes=True)
        self._log.info('Asset Guides have been successfully mirrored.')
        # root = self.root_limb_model
        # self.asset_controller.recursive_mirror_limb_guides(
        #     root, from_side=SupaSide.LEFT, mirror_vector=(-1, 1, 1),
        #     custom_shapes=True)

    @measure_elapsed_time
    @show_error_dialog
    def delete_asset_rig(self):
        """
        Delete the rig for every limb of the asset
        """
        dialog = ConfirmDialog(
            'Do you really want to delete the entire rig?')
        if dialog.exec_():
            self.show_progress_dialog('delete_asset_rig')
            self.backup_skin_weights()
            self._delete_asset_rig(self.asset)
    # endregion

    # region Private Methods
    def _get_user_name_input(self) -> str:
        """
        Returns:
            character name from the scene, and query it from user if None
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
                pre_filled_name = self._model.pipe.asset_name
            except Exception as e:
                LOGGER.warning(str(e))
        return get_asset_name(pre_filled_name, parent=self._view)

    @undoable
    @show_error_dialog
    @log_time_and_status
    def delete_asset_limbs(self, asset):
        """
        Delete all children limbs of the root
        """
        message = ('You are about to delete all limbs from the scene and '
                   'loose the asset structure.\nOnly the root limb will '
                   'remain.\nDo you wish to continue?')
        if not get_user_confirm(message):
            cancel_message = 'Deletion cancelled by user.'
            LOGGER.warning(cancel_message)
            self.log.warning(cancel_message)
            self._maya_view.message(cancel_message)
            return

        self.show_progress_dialog()

        self._view.progress_dialog.start(asset, asset.size * 4)
        LOGGER.info(f'self.protected_groups: '
                    f'{self._model.delete_protected_groups}')
        asset.delete_all_limbs(
                memory_locs=self._model.delete_memory_locs,
                protected_groups=self._model.delete_protected_groups)
        self._root_limb_models = []

    @log_time_and_status
    def _build_asset_rig(self, asset: Asset, rebuild: bool = False,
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
        self._maya_view.close_node_editor()
        # LOGGER.flush_log_file()

        self._view.progress_dialog.start(asset, asset.size)

        asset.build_all_rig(actorize_msh_grp=self._model.constraint_msh_grp)

        if auto_skin:
            self._restore_skin_weights()

        project_name = self._model.pipe.project_name
        self._run_asset_patch(project_name, asset)

        self.set_animation_mode()

    @measure_elapsed_time
    @undoable
    def _build_or_rebuild_asset_rig(self, asset):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        try:
            self._build_asset_rig(asset=asset)
        except ExistingRigError as e:
            if self._view.get_user_confirm(f'{e}\nWould you like to rebuild '
                                         f'them?'):
                self.backup_skin_weights()
                self._delete_asset_rig(asset)
                self._build_asset_rig(asset, rebuild=True)
            else:
                self._report.print_final_report()
                raise e

    def _run_asset_patch(self, project_name: str, asset: Asset) -> bool:
        """
        Args:
            project_name: project name str.
            asset: MayaAsset instance.

        Returns:
            True if a patch has been run, False otherwise.
        """
        self._view.progress_dialog.start(asset, 1)
        self._log.info('Running asset patch')

        patch = get_asset_patch_function(project_name, asset.name)
        if patch:
            self._log.info(f'Running asset patch function: {patch}')
            patch()
            self._view.progress_dialog.increment_progress()
            self._log.info(f'Asset Patch has been successfully ran on asset: '
                          f'{asset.name}.')
            return True
        else:
            self._log.warning(f'No Patch could be found from project_name: '
                             f'{project_name}, asset: {asset.name}.')
            return False

    def _restore_skin_weights(self):
        """
        If a non-empty all_skin_set has geometry members, tries to import
        saves skin weights on them.
        """
        all_skin_set_members = self._skinning_facade.all_skin_set_members
        if not all_skin_set_members:
            return

        amount = len(all_skin_set_members)
        self._view.progress_dialog.start(all_skin_set_members, amount)
        self._log.info(f'Restoring skin weights on {amount} geometries.')
        try:
            self._skinning_facade.import_skin_weight_on_items(
                    all_skin_set_members)
        except Exception as e:
            self._log.warning(str(e))
        finally:
            self._log.info('Successfully restored skin weights.')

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
        selected_transforms = self.selected_transforms
        print(selected_transforms)
        height, size = get_height_and_size_from_items(selected_transforms)
        LOGGER.info(f'height: {height}')
        LOGGER.info(f'size: {size}')

        asset = self.get_initialized_asset()

        steps = [(self.build_all_guides, (asset, height, size)),
                 (self.build_all_mod, (asset, selected_transforms))]
        depth = len(steps)
        self._view.progress_dialog.start(asset.root.progress, depth)

        for i, (step, args )in enumerate(steps):
            step(*args)

        return asset

    @log_time_and_status
    def _build_asset_mod(self, asset, rebuild=False):
        """
        - Build the mod geometries for every limb of the asset (you need to
        create an asset and build its guides first).
        """
        # particle = 're -' if rebuild else ''
        self._maya_view.close_node_editor()
        # LOGGER.flush_log_file()
        self._view.progress_dialog.start(asset, asset.size)
        asset.build_all_mod()

        # self.log.info(f'Asset Mod has been successfully {particle}built.')

    @log_time_and_status
    def _delete_asset_mod(self, asset):
        """
        Delete the rig for every limb of the asset
        """
        self._view.progress_dialog.start(asset, asset.size)
        asset.delete_all_mod()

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
                self._report.print_final_report()
                raise e

    @measure_elapsed_time
    @log_time_and_status
    def backup_skin_weights(self):
        """
        Save skin weights from every geometry that is a member of the
        all_skin_set.
        """
        amount = len(self._skinning_facade.all_skin_set_members)
        self._view.progress_dialog.start(self.skin_controller, amount)
        self._log.debug(f'all_skin_set has: {amount} member geometries.')
        try:
            self._skinning_facade.export_all_skin_set_members_skin_weights()
            self._log.info('Successfully exported skin weights.')
        except NoAllSkinSetMembersError as e:
            self._log.warning(str(e))

    @measure_elapsed_time
    def _delete_asset_rig(self, asset: Asset):
        """
        Delete the rig for every limb of the asset
        """
        self._view.progress_dialog.start(asset, asset.size)
        self._log.info('Deleting asset rig')
        asset.delete_all_rig()
        self._log.info('Asset Rig has been successfully deleted.')
    # endregion
