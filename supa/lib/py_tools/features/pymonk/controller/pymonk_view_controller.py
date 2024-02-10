from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.assets.asset_structures import AssetStructures
from smks_core.rigging.pymonk.assets.maya_asset import MayaAsset
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
from smks_core.rigging.pymonk.limbs.maya_limbs.model.maya_limb_model import \
    MayaLimbModel
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.rigging.pymonk.pymonk_exceptions import (ExistingGuidesError,
                                                        ExistingRigError, )
from smks_core.rigging.pymonk.limbs.settings import LimbSettingsManager
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.utils.maya.bounding_boxes import (get_max_bounding_size,
                                                 get_dimensions,
                                                 get_items_bounding_box,
                                                 get_dimensions_from_b_box, )
from smks_core.utils.maya.decorators import undoable
from smks_core.utils.maya.hierarchy import get_transforms_recursive
from smks_core.utils.python.decorators import measure_elapsed_time
from smks_core.utils.python.dict_tools import count_key_occurrences
from smks_core.utils.python.json_tools import get_ordered_dict_from_file

from supa.lib.py_tools.features.pymonk.controller._view_controller import (
    ViewController)
from supa.lib.py_tools.features.pymonk.controller.pymonk_model_controller \
    import PymonkModelController
from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.anim_graph_nodes import \
    (FkAnim, IkAnim, BendAnim, MicroAnim, )
from supa.lib.py_tools.features.pymonk.view.body.graph_views.graph_items.limb_graph_nodes import \
    LimbNode
from supa.lib.py_tools.features.pymonk.view.context_menus.asset_context_menus \
    import AssetEditMenu
from supa.lib.py_tools.features.pymonk.view.context_menus.limb_context_menus \
    import LimbEditMenu
from supa.lib.py_tools.features.pymonk.view.dialogs.progress_dialog import (
    ProgressDialog)
from supa.lib.py_tools.features.pymonk.view.context_menus.\
    selection_context_menu import SelectContextMenu
from supa.lib.py_tools.features.pymonk.view.dialogs.mirror_limbs_dialog import (
    MirrorLimbsDialog)
from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import (
    ConfirmDialog)


class PymonkViewController(PymonkModelController):
    class ModesEnum:
        LIMBS = 'Limbs'
        GUIDES = 'Guides'
        ANIMS = 'Anims'

    def __init__(self, model, view):
        super().__init__(model)
        self._view_controller = ViewController(view)
        self._progress_dialog = ProgressDialog(self.view)
        self.modes = (self.ModesEnum.LIMBS, self.ModesEnum.GUIDES,
                      self.ModesEnum.ANIMS)

        self.mode_callbacks = {self.ModesEnum.LIMBS: self.set_limbs_mode,
                               self.ModesEnum.GUIDES: self.set_guides_mode,
                               self.ModesEnum.ANIMS: self.set_animation_mode}

    @property
    def view_controller(self):
        return self._view_controller

    @property
    def view(self):
        return self.view_controller.view

    @property
    def current_model(self):
        graph = self.view.current_graph
        return graph.model

    @property
    def current_asset(self):
        model = self.current_root_limb_model
        current_asset = MayaAsset(model) if model else None
        return current_asset

    @property
    def progress_dialog(self):
        return self._progress_dialog

    @property
    def memory_locs(self):
        return self.model.memory_locs

    @property
    def protected_groups(self):
        return self.model.protected_groups

    @property
    def selected_fk_anims(self):
        return self.maya_controller.selected_controllers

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

    def set_controller(self):
        self.view.set_controller(self)

    def show_view(self, *args, **kwargs):
        self.view_controller.show_view(*args, **kwargs)

    def _create_asset(self):
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        self.maya_controller.select_items([])
        return MayaAsset(model=None, name=self._get_user_name_input(),
                         naming_convention_name=self.ui_naming_convention_name)

    def _build_asset_guides(self, asset, rebuild=False):
        """
        Create asset guides for every limb of the asset.
        """
        particle = 're -' if rebuild else ''
        self.maya_controller.close_node_editor()
        self.progress_dialog.start_progress(asset, asset.size,
                                            status='Building asset guides')

        asset.build_all_guides()
        self.progress_dialog.end_progress(f'Asset Guides have been '
                                          f'successfully {particle}built.')
        # self.maya_controller.set_maya_to_guides_mode()

    def _build_asset_mod(self):
        """
        Build the mod of every limb in the asset starting from the root.
        """
        self.maya_controller.close_node_editor()
        asset = self.asset
        self.progress_dialog.start_progress(asset, asset.size,
                                            status='Building asset mod')
        asset.build_all_mod()
        self.progress_dialog.end_progress('Asset Mod has been successfully '
                                          'built.')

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

    def _build_asset_rig(self, asset, rebuild=False):
        """
        - Build the rig controllers for every limb of the asset
        - constrain the msh_grp to the fly anim controller (optional).
    (you need to create an asset and build its guides first).
        """
        particle = 're -' if rebuild else ''
        self.maya_controller.close_node_editor()
        LOGGER.flush_log_file()
        self.progress_dialog.start_progress(asset, asset.size,
                                            status='Building asset rig')
        asset.build_all_rig(actorize_msh_grp=self.constraint_msh_grp)
        self.set_animation_mode()
        self.progress_dialog.end_progress('Asset Rig has been successfully '
                                          f'{particle}built.')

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

        self._build_asset_mod()
        asset.add_msh_grp_content(selected_transforms)

        return asset

    @undoable
    @notify_user
    def create_asset(self):
        """
        Check if no asset_root already exists in the scene. If not,
        ask user to input a new original character name and order model to
        create a new character instance named accordingly.
        Triggers character representation in the graph view as well.
        """
        self._create_asset()

    @undoable
    @notify_user
    def rename_asset(self):
        """
        Rename existing asset by setting a new name in the
        'asset_name' attribute of the 'root' LimbLoc instance in the scene.
        """
        # self.asset_controller.asset_name = self._get_user_name_input()
        self.asset.name = self._get_user_name_input()

    @measure_elapsed_time
    @undoable
    @notify_user
    def build_asset_guides(self, rebuild=False):
        """
        Create asset guides for every limb of the asset.
        """
        particle = 're -' if rebuild else ''
        self.maya_controller.close_node_editor()
        asset = self.asset
        self.progress_dialog.start_progress(asset, asset.size,
                                            status='Building asset guides')

        asset.build_all_guides()
        self.progress_dialog.end_progress(f'Asset Guides have been '
                                          f'successfully {particle}built.')
        # self.maya_controller.set_maya_to_guides_mode()

    @undoable
    @notify_user
    def delete_asset_guides(self):
        """
        Delete asset guides for every limb of the asset.
        """
        self._delete_asset_guides(asset=self.asset)

    @undoable
    @notify_user
    def _delete_asset_guides(self, asset):
        """
        Delete asset guides for every limb of the asset.
        """
        self.maya_controller.close_node_editor()
        self.progress_dialog.start_progress(asset, asset.size,
                                            status='Deleting asset guides')
        asset.delete_all_guides()
        self.progress_dialog.end_progress(f'Asset Guides have been '
                                          f'successfully deleted.')
        # self.maya_controller.set_maya_to_limbs_mode()

    @measure_elapsed_time
    @undoable
    @notify_user
    def build_or_rebuild_asset_guides(self):
        """
        Create or rebuild asset guides for every limb of the asset.
        """
        asset = self.asset
        try:
            self._build_asset_guides(asset=asset)
        except ExistingGuidesError as e:
            rebuild = self._get_user_confirm(f'{e}.\nWould you like to rebuild '
                                             f'them?')
            if rebuild:
                self._delete_asset_guides(asset=asset)
                self._build_asset_guides(asset=asset, rebuild=True)
            else:
                raise e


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
        self._create_asset_guides_and_msh_grp()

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
        self._create_asset_guides_and_msh_grp()
        self._build_asset_rig(asset=self.asset)

    def import_asset_structure(self):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        self._import_asset_structure(asset=self.asset)

    @undoable
    @notify_user
    def _import_asset_structure(self, asset):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        user_file_path = self._get_asset_structure_export_file_path(load=True)
        asset_structure_dict = get_ordered_dict_from_file(user_file_path)
        self.progress_dialog.start_progress(asset, asset.size,
                                            status='Applying asset structure')
        asset.apply_preset(asset_structure_dict)
        self.progress_dialog.end_progress('Asset Structure has been '
                                          'successfully applied.')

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
        self.progress_dialog.start_progress(asset, depth,
                                            status='Applying preset')
        asset.apply_preset(asset_structure_dict)
        self.progress_dialog.end_progress('Preset has been successfully '
                                          'applied.')

    @undoable
    @notify_user
    def build_asset_mod(self):
        """
        Build the mod of every limb in the asset starting from the root.
        """
        self._build_asset_mod()

    @undoable
    @notify_user
    def build_asset_rig(self, rebuild=False):
        """
        - Build the rig controllers for every limb of the asset
        - constrain the msh_grp to the fly anim controller (optional).
    (you need to create an asset and build its guides first).
        """
        self._build_asset_rig(asset=self.asset, rebuild=rebuild)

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
    def _build_or_rebuild_asset_rig(self, asset):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        try:
            self._build_asset_rig(asset=asset)
        except ExistingRigError as e:
            rebuild = self._get_user_confirm(f'{e}.\nWould you like to rebuild '
                                             f'them?')
            if rebuild:
                self._delete_asset_rig(asset=asset)
                self._build_asset_rig(asset=asset, rebuild=True)
            else:
                raise e

    def delete_asset_mod(self):
        """
        Delete the mod for every limb of the asset
        """
        asset = self.asset
        self.progress_dialog.start_progress(asset, asset.size,
                                            status='Deleting asset mod')
        asset.delete_all_mod()
        self.progress_dialog.end_progress('Asset Mod has been successfully '
                                           'deleted.')

    def delete_asset_rig(self):
        """
        Delete the rig for every limb of the asset
        """
        self._delete_asset_rig(asset=self.asset)

    def _delete_asset_rig(self, asset):
        """
        Delete the rig for every limb of the asset
        """
        self.progress_dialog.start_progress(asset, asset.size,
                                            status='Deleting asset rig')
        asset.delete_all_rig()
        self.progress_dialog.end_progress('Asset Rig has been successfully '
                                           'deleted.')

    @undoable
    @notify_user
    def delete_asset_limbs(self):
        """
        Delete all children limbs of the root
        """
        self._delete_asset_limbs(asset=self.asset)


    @undoable
    @notify_user
    def _delete_asset_limbs(self, asset):
        """
        Delete all children limbs of the root
        """
        self._get_user_confirm('You are about to delete all limbs from the '
                               'scene and loose the asset structure.\nYou '
                               'won\'t be able to generate guides or rig '
                               'controllers without creating a new asset.\nDo '
                               'you wish to continue?')
        self.progress_dialog.start_progress(asset, asset.size,
                                            status='Deleting asset limbs')
        asset.add_handler(self.progress_dialog.increment_progress)
        LOGGER.info(f'self.memory_locs: {self.memory_locs}')
        LOGGER.info(f'self.protected_groups: {self.protected_groups}')
        asset.delete_all_limbs(memory_locs=self.memory_locs,
                               protected_groups=self.protected_groups)
        self._root_limb_models = []
        self.progress_dialog.end_progress('Asset Limbs have been successfully '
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

    @undoable
    @notify_user
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        """
        self._mirror_asset_limbs(asset=self.asset)

    @undoable
    @notify_user
    def _mirror_asset_limbs(self, asset):
        """
        Mirror all sided limbs that should be mirrored
        """
        self.maya_controller.close_node_editor()
        self.progress_dialog.start_progress(asset, asset.size,
                                            status='Mirroring asset limbs')
        asset.mirror_all_limbs()
        self.progress_dialog.end_progress('Asset Limbs have been successfully '
                                          'mirrored.')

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

    def select_additional_anims(self):
        assets = self.assets
        assert assets, f'Expected an assets, got: {assets}'
        all_anims = set(self.maya_controller.anim_controllers)
        asset_anims = set()
        for asset in assets:
            asset_anims = asset_anims.union(set(asset.recursive_child_anims))
        additional_anims = list(all_anims - asset_anims)
        self.message(f'Found {len(additional_anims)} that are not connected '
                     f'to assets: {[asset.name for asset in assets]}.')
        self.maya_controller.select_items(additional_anims)

    # def set_level_of_detail(self, level):
    #     """
    #     Set the level of detail for the nodes in the current model.
    #
    #     Args:
    #         level: The level of detail.
    #
    #     Returns:
    #         None.
    #     """
    #     # self.message(f'level of detail: {level}')
    #     visible_types = [(LimbNode, FkAnim, IkAnim),
    #                      (LimbNode, FkAnim, IkAnim, LeaderAnim,),
    #                      (LimbNode, FkAnim, IkAnim, LeaderAnim, FollowerAnim,)]
    #     for node, maya_node in self.current_model.nodes.items():
    #         state = any([isinstance(node, _type)
    #                      for _type in visible_types[level]])
    #         node.setVisible(state)
    #         if isinstance(maya_node, MayaLimbModel):
    #             limb = MayaLimb(maya_node)
    #             limb.set_level_of_detail(level)

    def set_level_of_detail(self, level):
        """
        Set the level of detail for the nodes in the current model.

        Args:
            level: The level of detail.

        Returns:
            None.
        """
        # self.message(f'level of detail: {level}')
        LOGGER.info(f'self.current_asset: {self.current_asset}')
        self.current_asset.set_level_of_detail(level, recursive=True)
        # visible_types = [(LimbNode, FkAnim, IkAnim),
        #                  (LimbNode, FkAnim, IkAnim, LeaderAnim,),
        #                  (LimbNode, FkAnim, IkAnim, LeaderAnim, FollowerAnim,)]
        # for node, maya_node in self.current_model.nodes.items():
        #     state = any([isinstance(node, _type)
        #                  for _type in visible_types[level]])
        #     node.setVisible(state)
        #     if isinstance(maya_node, MayaLimbModel):
        #         limb = MayaLimb(maya_node)
        #         limb.set_level_of_detail(level)

    def select_all(self):
        """
        Select all asset's controllers
        """
        asset = self.current_asset
        assert asset, f'Expected an asset, got: {asset}'
        all_asset_controllers = asset.recursive_child_anims
        self.maya_controller.select_items(all_asset_controllers)
        self.message(f'Selected {len(all_asset_controllers)} animation '
                     f'controllers.')

    @undoable
    @measure_elapsed_time
    def flip_selected(self):
        """
        Flip selected controllers
        """

        asset = self.current_asset
        assert asset, f'Expected an asset, got: {asset}'

        selected_anims = self.selected_fk_anims
        assert selected_anims, f'Expected selected_anims, got: {selected_anims}'

        amount = len(selected_anims)
        self.progress_dialog.start_progress(asset, amount,
                                            status=f'Getting mirror table from '
                                                   f'{amount} selected '
                                                   f'controllers')
        LOGGER.info(f'Querying mirror table from side: {self.from_side}...')
        mirror_table = asset.get_mirror_table(selected_anims,
                                              from_side=self.mirror_from_side)
        self.progress_dialog.end_progress(f'mirror_table has been '
                                          f'successfully queried.')

        # ---------------------------------------------------
        filtered_amount = len(mirror_table)
        self.progress_dialog.start_progress(asset, filtered_amount,
                                            status=f'Mirroring '
                                                   f'{filtered_amount} '
                                                   f'filtered controllers')
        mirrored = asset.flip_anims_from_table(mirror_table)
        self.progress_dialog.end_progress(f'{mirrored}/{amount} controllers '
                                          f'have been successfully mirrored.')

        # self.message(f'Mirrored {all_asset_controllers} controllers.')

    @undoable
    @measure_elapsed_time
    def mirror_selected(self):
        """
        Mirror selected controllers
        """

        asset = self.current_asset
        assert asset, f'Expected an asset, got: {asset}'

        selected_anims = self.selected_fk_anims
        assert selected_anims, f'Expected selected_anims, got: {selected_anims}'

        amount = len(selected_anims)
        self.progress_dialog.start_progress(asset, amount,
                                            status=f'Getting mirror table from '
                                                   f'{amount} selected '
                                                   f'controllers')
        LOGGER.info(f'Querying mirror table from side: {self.from_side}...')
        mirror_table = asset.get_mirror_table(selected_anims,
                                              from_side=self.from_side)
        self.progress_dialog.end_progress(f'mirror_table has been '
                                          f'successfully queried.')

        # ---------------------------------------------------
        filtered_amount = len(mirror_table)
        self.progress_dialog.start_progress(asset, filtered_amount,
                                            status=f'Mirroring '
                                                   f'{filtered_amount} '
                                                   f'filtered controllers')
        mirrored = asset.mirror_anims_from_table(mirror_table)
        self.progress_dialog.end_progress(
            f'{mirrored}/{amount} controllers '
            f'have been successfully mirrored.')

        # self.message(f'Mirrored {all_asset_controllers} controllers.')

    def reset_selected(self):
        """
        Reset selected controllers
        """
        asset = self.current_asset
        assert asset, f'Expected an asset, got: {asset}'

        selected_anims = self.selected_fk_anims
        assert selected_anims, f'Expected selected_anims, got: {selected_anims}'

        amount = len(selected_anims)

        self.progress_dialog.start_progress(asset, amount,
                                            status=f'Resetting {amount} '
                                                   f'selected controllers')
        self.maya_controller.reset_anim_controllers(selected_anims)
        self.progress_dialog.end_progress(f'{amount} controllers have been '
                                          f'successfully reset.')

        self.message(f'Reset {amount} controllers.')
