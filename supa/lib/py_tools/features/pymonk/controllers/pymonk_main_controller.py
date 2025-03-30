import logging
import traceback
from typing import List, Optional

from smks_core.src.logging import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.maya.selection.pymel import get_selected_deformables
from smks_core.src.pymonk.api.facades.pymonk_facade import PymonkFacade
from smks_core.src.pymonk.api.facades.pymonk_guides_facade import (
    PymonkGuidesFacade)
from smks_core.src.pymonk.api.facades.assets_facade import AssetsFacade
from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.pymonk.api.controllers._pymonk_asset_controller import (
    _PymonkAssetController)

from smks_core.src.pymonk.core.exceptions.limbs.guides import (
    ExistingGuidesError)
from smks_core.src.pymonk.core.limbs.settings.tools import (
    get_limb_settings_names, is_custom_build_type, get_limb_settings)
from smks_core.src.pymonk.core.maya.limb_part_tools.limb_build_tools import (
    delete_limb_and_children)
from smks_core.src.pymonk.core.maya.limb_part_tools.limb_geometries import (
    add_limb_geometries, remove_limb_geometries)
from smks_core.src.pymonk.core.maya.limb_tools import (
    add_child_limb, set_follower_limbs_from_selection)
from smks_core.src.pymonk.core.maya.limb_type_tools import (
    get_maya_limb_from_model)
from smks_core.src.pymonk.core.maya.maya_assets.maya_asset_tools import (
    get_maya_asset_from_root_limb_model)

from smks_core.src.pymonk.core.maya.maya_limb_models.hierarchy import (
    parent_limb_models)
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.core.maya.maya_limb_models.utils import (
    update_limb_models, get_selected_limb_models)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb

from smks_core.src.python.observer_pattern import connect_signals_to_slots
from smks_core.src.python.time import measure_elapsed_time
from supa.lib.py_tools.features.pymonk.controllers._decorators import (
    update_asset_display)
from supa.lib.py_tools.features.pymonk.controllers.view_controllers.\
    _pymonk_graph_view_controller import _PymonkGraphViewController
from supa.lib.py_tools.features.pymonk.controllers.view_controllers.\
    _pymonk_view_anim_facade import _PymonkViewAnimFacade
from supa.lib.py_tools.features.pymonk.controllers.view_controllers.\
    pymonk_view_asset_controller import PymonkViewAssetController
from supa.lib.py_tools.features.pymonk.controllers.view_controllers.\
    context_menu_controller import ContextMenuController
from supa.lib.py_tools.features.pymonk.controllers.view_controllers.\
    pymonk_view_controller import PymonkViewController
from supa.lib.py_tools.features.pymonk.facades.pymonk_view_guides_facade\
    import PymonkViewGuidesFacade

from supa.lib.py_tools.features.pymonk.logging.dialog_log_handler import (
    DialogLogHandler)
from supa.lib.py_tools.features.pymonk.views.dialogs.change_limb_type_dialog\
    import ChangeLimbTypeDialog
from supa.lib.py_tools.features.pymonk.views.dialogs.confirm_dialog import (
    ConfirmDialog)
from supa.lib.py_tools.features.pymonk.views.dialogs.progress_overview_dialog\
    import ProgressOverviewDialog
from supa.lib.py_tools.features.pymonk.views.utils import LimbAttributeChange
from smks_core.src.qt.decorators import show_error_dialog


class PymonkMainController:
    """
    Concern: Handle the glue between the View and the Models
    """
    def __init__(self, model, view):
        self._model = model
        self._view = view

        self._assets_facade = AssetsFacade()
        self._pymonk_facade = PymonkFacade()
        self._maya_view = MayaViewFacade()
        self._guides_facade = PymonkGuidesFacade()
        self._anim_facade = _PymonkViewAnimFacade()

        self._asset_controller = _PymonkAssetController()
        self._view_asset_controller = PymonkViewAssetController()
        self._view_guides_facade = PymonkViewGuidesFacade()

        self._progress_dialog = ProgressOverviewDialog('Pymonk Log', view)
        # Create the custom logging handler
        self._handler = DialogLogHandler()
        self._handler.setLevel(logging.DEBUG)
        self._handler.set_dialog(self._progress_dialog)

        # Create a logger and attach the handler
        self._log = logging.getLogger(__name__)
        self._log.setLevel(logging.DEBUG)
        self._log.addHandler(self._handler)

        self._view_controller = PymonkViewController(model, view)
        self._graph_controller = _PymonkGraphViewController(model, view)
        self._context_menu_controller = ContextMenuController(view)

        # Signals management
        self._signal_to_slot_dict = self._view_controller.signal_to_slot_dict
        self._signal_to_slot_dict.update({
            view.context_menu_requested:
                self._context_menu_controller.get_and_open_context_menu,

            view.graph_selection_changed:
                self._graph_controller.handle_graph_selection_changed,

            # Signals
            view.select_and_apply_preset_clicked: self.select_and_apply_preset,
            view.add_child_limb_on_selected_clicked:
                self.add_child_limb_on_selected,
            view.mirror_asset_limbs_clicked: self.mirror_asset_limbs,
            view.delete_asset_limbs_clicked: self.delete_asset_limbs,

            # LimbSettingsWidget
            view.limbs_attribute_changed: self._set_limbs_attribute,

            # LimbsButtonsWidget
            view.export_preset_clicked:
                self._asset_controller.export_preset_from_asset_structure,
            view.print_asset_structure_clicked:
                self._asset_controller.print_asset_structure,
            view.update_limb_models_clicked: update_limb_models,
            # view.select_and_apply_preset_clicked: self.change_limb_type,
            view.change_limb_type_clicked: self.change_limb_type,

            # PymonkFooterWidget
            view.refresh_clicked: self.update_current_asset_display,
            view.fit_view_clicked: self._graph_controller.fit_view,
            view.set_background_clicked: self.set_background_path,
            view.select_additional_anims_clicked:
                self._anim_facade.select_additional_anims,
            view.show_log_clicked: self.show_progress_dialog,

            view.print_guides_matrix_clicked:
                self._guides_facade.print_guides_matrix_dict
        })

    # region Properties
    @property
    def model(self):
        return self._model

    @property
    def view(self):
        return self._view

    @property
    def asset_controller(self) -> _PymonkAssetController:
        return self._asset_controller

    @property
    def root_limb_models(self):
        return self._assets_facade.root_limb_models

    @property
    def assets(self):
        return self._assets_facade.assets

    @property
    def selected_root_limb_model(self) -> Optional[MayaLimbModel]:
        """
        Returns:
            MayaLimbModel root, based on model's current_root_limb_model_index.
        """
        models = self.root_limb_models
        if not models:
            return None
        return models[self.model.current_root_limb_model_index]

    @property
    def selected_asset(self):
        model = self.selected_root_limb_model
        if not model:
            return None
        # current_asset = MayaAsset(model) if model else None
        asset = get_maya_asset_from_root_limb_model(model)
        if asset:
            return asset
        return None

    @property
    def selected_limbs(self):
        return [get_maya_limb_from_model(get_selected_limb_models())]

    @property
    def target_limbs(self):
        return self._graph_controller.target_limbs

    @property
    def last_selected_limb(self):
        limb_model = self._graph_controller.get_last_selected_limb_model()
        if not limb_model:
            return None
        limb = self.model.limbs.get(limb_model)
        if limb is None:
            self.asset.initialize_limb_model()
            limb = self.asset_controller.get_initialized_pymel_limb(limb_model)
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
    def selected_limb(self) -> MayaLimb:
        selected_limbs = self.selected_limbs
        assert len(selected_limbs) == 1, ('Expected exactly 1 selected limb, '
                                          f'got {len(selected_limbs)}.')
        return selected_limbs[0]

    @property
    def mirror_vector(self):
        return self.model.mirror_vector
    # endregion

    # region Public Methods
    def initialize(self):
        # self.view.set_controller(self)
        connect_signals_to_slots(self._signal_to_slot_dict)
        if self.assets:
            self.update_current_asset_display()

        self.view.set_asset_namespaces(self._assets_facade.asset_namespaces)
        self._view_controller.show_view()

    @update_asset_display
    def create_asset(self):
        return self._view_asset_controller.create_asset()

    @update_asset_display
    def create_asset_guides_and_msh_grp(self):
        self._view_controller.create_asset_guides_and_msh_grp()

    @update_asset_display
    def delete_asset(self):
        self._view_controller.delete_asset()

    @update_asset_display
    def rename_asset(self):
        """
        Rename existing asset by setting a new name in the
        'asset_name' attribute of the 'root' LimbLoc instance in the scene.
        """
        self._view_asset_controller.rename_asset()

    @update_asset_display
    def select_and_apply_preset(self):
        """
        Apply an asset preset like biped, quadruped insect or arachnid to the
        current asset.
        """
        self._view_asset_controller.select_and_apply_preset()

    @update_asset_display
    def set_follower_limbs(self):
        set_follower_limbs_from_selection(self.selected_limbs)

    @update_asset_display
    def set_background_path(self):
        """Set a background image file path"""
        path = self._maya_view.get_user_file_path()
        self.selected_asset.background_path = path

    @undoable
    @show_error_dialog
    def change_limb_type(self):
        """
        Change limb type
        """
        limbs = self.selected_limbs
        LOGGER.info(f'Changing {len(limbs)} limbs\'s type...')
        for limb in limbs:
            dialog = ChangeLimbTypeDialog(limb_name=limb.sided_unique_label,
                                          limb_color=limb.color,
                                          build_type=limb.build_type,
                                          limb_label=limb.type)
            dialog.set_controller(self)

            result = dialog.exec_()
            LOGGER.info(f'result: {result}')

            if result:
                LOGGER.info('Changing limb_type...')
                limb.build_type = dialog.build_type.lower()

    @undoable
    @show_error_dialog
    @update_asset_display
    def parent_selected_limbs(self):
        """
        Parent every selected limb to the last limb selected.
        """
        parent_limb_models(get_selected_limb_models())

    @show_error_dialog
    @update_asset_display
    def reparent_limb(self, *args, **kwargs):
        """
        Run reparent_limb method and then update graph view asset display
        Args:
            *args:
            **kwargs:
        """
        self._asset_controller.reparent_limb(*args, **kwargs)

    def add_child_limb_on_hovered(self):
        self._add_child_limb_to_limbs(self.selected_asset, self.target_limbs)

    def add_child_limb_on_selected(self):
        """ """
        self._add_child_limb_to_limbs(self.selected_asset, self.selected_limbs)

    def update_current_asset_display(self):
        """
        Update both the asset label and the graph to display the latest
        state of the asset.
        """
        try:
            self._graph_controller.update_asset_display(self.selected_asset)
        except Exception as e:
            traceback.print_exc()
            self._log.error(f'{e} occurred when trying to update the current '
                           'asset display.')

    def create_or_rebuild_guides_on_hovered(self):
        """
        Create given limb's guide
        """
        self._create_or_rebuild_guides_on_limbs(self.target_limbs)

    @undoable
    @show_error_dialog
    @update_asset_display
    def mirror_hovered_limbs(self):
        self._mirror_limbs(self.target_limbs)

    @update_asset_display
    def mirror_asset_limbs(self):
        """
        Mirror all sided limbs that should be mirrored
        """
        self._view_asset_controller.mirror_asset_limbs()

    @update_asset_display
    def import_asset_structure(self):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        self._view_asset_controller._import_asset_structure(
                asset=self.selected_asset)

    @undoable
    @show_error_dialog
    def mirror_limb_guides(self):
        for target_limb in self.target_limbs:
            target_limb.mirror_guides(from_side=self.model.from_side,
                                      mirror_vector=self.mirror_vector,
                                      custom_shapes=False)
            # self.asset_controller.mirror_limb_guides(target_limb,
            #                                          custom_shapes=False)

    @update_asset_display
    def delete_asset_guides(self):
        """
        Delete asset guides for every limb of the asset.
        """
        dialog = ConfirmDialog('Do you really want to delete all the guides?')
        if dialog.exec_():
            self._view_guides_facade._delete_asset_guides(
                    asset=self.selected_asset)

    @update_asset_display
    def delete_asset_limbs(self):
        self._view_asset_controller._delete_asset_limbs(
                asset=self.selected_asset)

    @undoable
    @show_error_dialog
    def add_limb_geometries_on_hovered(self):
        geometries = get_selected_deformables()
        amount = len(geometries)
        for limb in self.target_limbs:
            add_limb_geometries(limb, geometries)
            self._maya_view.message(f'Added {amount} geometries to'
                                        f' {limb}.')

    @undoable
    @show_error_dialog
    def remove_limb_geometries_from_hovered(self):
        for limb in self.target_limbs:
            remove_limb_geometries(limb)
            self._maya_view.message(f'Removed all geometries from {limb}.')

    @undoable
    @show_error_dialog
    @update_asset_display
    def delete_hovered_limbs(self):
        """
        Delete all targeted pymel limbs and update graph view display
        """
        for limb in self.target_limbs:
            try:
                # limb.delete()  # Deprecated
                delete_limb_and_children(limb)
            except Exception as e:
                LOGGER.warning(str(e))
                pass

    @update_asset_display
    def delete_asset_rig(self):
        super().delete_asset_rig()

    @undoable
    @show_error_dialog
    def build_asset_rig(self, rebuild=False):
        """
        - Build the rig controllers for every limb of the asset
        - constrain the msh_grp to the fly anim controller (optional).
    (you need to create an asset and build its guides first).
        """
        self.show_progress_dialog('build_asset_rig')
        self._view_controller._build_asset_rig(asset=self.selected_asset,
                                               rebuild=rebuild)

    @measure_elapsed_time
    @undoable
    @show_error_dialog
    def build_or_rebuild_asset_rig(self):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        self._view_controller._build_or_rebuild_asset_rig(
                asset=self.selected_asset)

    @undoable
    @show_error_dialog
    @update_asset_display
    def delete_hovered_limbs_rig(self):
        """
        Delete all targeted pymel limbs and update graph view display
        """
        target_limbs = self.target_limbs
        for limb in target_limbs:
            limb.delete_rig()

    def show_progress_dialog(self, title: str=None):
        if title:
            self._log.info(f'\n{title}')
        self._progress_dialog.show()

    def get_limb_edit_action_settings(self):
        """
        DEPRECATED
        Subclassed get_limb_edit_action_settings method with hovered (from
        graph) methods.
        Returns:
             tuple (callback, icon_name).

        """
        return [(self.add_child_limb_on_hovered, 'add'),
                (self.parent_selected_limbs, 'parent'),
                (self.set_follower_limbs, 'follower'),
                (self.add_limb_geometries_on_hovered, 'geometries'),
                (self.remove_limb_geometries_from_hovered, 'geometries'),
                # (self.controller.mirror_limb, 'mirror_limb'),
                (self.delete_hovered_limbs, 'delete'),
                ('Guides', 'asset_guides'),
                (self.create_or_rebuild_guides_on_hovered, 'add'),
                (self.mirror_limb_guides, 'mirror_limb_guides'), (
                self.mirror_limb_guides_with_custom_shapes,
                'mirror_limb_guides_with_custom_shapes'),
                (self.delete_target_limbs_guides, 'delete'), ('Mod', 'eye'),
                (self.create_limb_mod, 'eye'), ('Rig', 'rig'),
                (self.build_limb_rig, 'add'),
                (self.connect_selected_anims_as_fk, 'fk'),
                (self.connect_selected_anims_as_ik, 'ik'),
                (self.connect_selected_anims_as_leader, 'leader'),
                (self.connect_selected_anims_as_follower, 'follower'),
                (self.reset_connected_fk_anims, 'fk'),
                (self.reset_connected_ik_anims, 'fk'),
                (self.reset_connected_leader_anims, 'leader'),
                (self.reset_connected_follower_anims, 'follower'),
                (self.delete_hovered_limbs_rig, 'delete'), ]
    # endregion

    # region Private Methods
    def _set_limbs_attribute(self, attribute_change: LimbAttributeChange):
        for limb in self.selected_limbs:
            limb.attribute.set(attribute_change.attribute,
                               attribute_change.value)

    def _mirror_limbs(self, limbs: List[MayaLimb]):
        for limb in limbs:
            self.asset.mirror(limb, mirror_vector=self.mirror_vector,
                              recursive=False)

    def _get_limb_label_from_build_type(self, build_type) -> str:
        """
        Args:
            build_type:

        Returns:
            - given build_type if build_type is not a custom_limb_type
            - user defined limb_label is build_type is a custom_limb_type

        """
        if is_custom_build_type(build_type):
            return self._view.get_limb_label_from_user()  # if custom
        else:
            return build_type  # default

    def _get_user_limb_settings(self):
        """
        Asks user for a Limb Type and then returns Limb Settings based on
        user's choice.
        Returns (LimbSettings):
            LimbSettings instance to create a new limb from.
        """
        limb_names = get_limb_settings_names()
        build_type = self._view.get_user_limb_type(limb_names)
        LOGGER.info(f'build_type: {build_type}')

        limb_label = self._get_limb_label_from_build_type(build_type)
        LOGGER.info(f'limb_label: {limb_label}')

        return get_limb_settings(build_type, limb_label=limb_label)

    @undoable
    @show_error_dialog
    @update_asset_display
    def _add_child_limb_to_limbs(self, asset: Asset, limbs: List[MayaLimb]):
        """
        Create a new limb and add it as a child of hovered limb, then update
        graph view asset display.
        Ask user for a limb type, create a new limb of this type and add it as
        a child of hovered limb.
        """
        child_limb_settings = self._get_user_limb_settings()
        LOGGER.info(f'child_limb_settings: {child_limb_settings}')
        self._progress_dialog.start(asset, len(limbs))
        for limb in limbs:
            # child_limb = asset.structure.add_child_limb(limb,
            #                                           child_limb_settings)
            root = asset.root
            child_limb = add_child_limb(root_model_name=root.model.name(),
                                        parent=root,
                                        limb_settings=child_limb_settings)
            LOGGER.info(f'Added new Child limb {child_limb} to {limb}.')
            LOGGER.info(f'child_limb.build_type: {child_limb.build_type}.')
            LOGGER.info(f'child_limb.type: {child_limb.type}.')
            self._log.info(f'Added new Child limb {child_limb} to {limb}.')

    @undoable
    @show_error_dialog
    def _create_or_rebuild_guides_on_limbs(self, limbs: List[MayaLimb]):
        """
        Create given limb's guide
        """
        for limb in limbs:
            try:
                limb.build_guides(recursive=False)
            except ExistingGuidesError as e:
                # If an ExistingGuidesError occurs, ask user if rebuild is
                # wanted
                dialog = ConfirmDialog(
                        f'{e}.\nWould you like to rebuild them?')
                if dialog.exec_():
                    # If yes, delete guides then run create function
                    limb.delete_guides(recursive=False)
                    limb.build_guides(recursive=False)
                else:
                    # Otherwise, raise the error
                    raise e
    # endregion
