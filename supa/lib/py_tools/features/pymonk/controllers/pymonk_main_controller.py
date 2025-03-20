import traceback
from typing import List

from smks_core.src.logging import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.pymonk.asset import Asset
from smks_core.src.pymonk.controllers._pymonk_asset_controller import \
    _PymonkAssetController
from smks_core.src.pymonk.controllers._pymonk_guides_controller import \
    _PymonkGuidesController
from smks_core.src.pymonk.exceptions.limbs.guides import ExistingGuidesError
from smks_core.src.pymonk.maya.limb_part_tools.limb_build_tools import \
    delete_limb_and_children
from smks_core.src.pymonk.maya.limb_part_tools.limb_geometries import (
    add_limb_geometries, remove_limb_geometries)
from smks_core.src.pymonk.maya.limb_tools import add_child_limb
from smks_core.src.pymonk.maya.limb_type_tools import get_maya_limb_from_model
from smks_core.src.pymonk.maya.maya_assets.maya_asset_tools import \
    get_maya_asset_from_root_limb_model
from smks_core.src.pymonk.maya.maya_limb_models.hierarchy import \
    parent_limb_models
from smks_core.src.pymonk.maya.maya_limb_models.utils import \
    get_selected_limb_models
from smks_core.src.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.python.observer_pattern import connect_signals_to_slots
from smks_core.src.python.time import measure_elapsed_time
from supa.lib.py_tools.features.pymonk.controllers._decorators import \
    update_asset_display
from supa.lib.py_tools.features.pymonk.controllers.view_controllers._pymonk_graph_view_controller import _PymonkGraphViewController
from supa.lib.py_tools.features.pymonk.controllers.view_controllers.context_menu_controller import \
    ContextMenuController
from supa.lib.py_tools.features.pymonk.controllers.view_controllers.pymonk_view_controller import \
    PymonkViewController
from supa.lib.py_tools.features.pymonk.views.dialogs.change_limb_type_dialog import \
    ChangeLimbTypeDialog
from supa.lib.py_tools.features.pymonk.views.dialogs.confirm_dialog import (
    ConfirmDialog)
from supa.lib.py_tools.features.pymonk.view.utils import LimbAttributeChange
from supa.lib.py_tools.qt.decorators import show_error_dialog


class PymonkMainController(PymonkViewController):
    """
    Concern: Managing the View and Graph Related Sub-Controllers
    """
    def __init__(self, model, view):
        super().__init__(model, view)
        self.read_only = False
        self._graph_controller = _PymonkGraphViewController(model, view)
        self._context_menu_controller = ContextMenuController(view)
        self._asset_controller = _PymonkAssetController()
        self._guides_controller = _PymonkGuidesController()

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
                self.export_preset_from_asset_structure,
            view.print_asset_structure_clicked: self.print_asset_structure,
            view.update_limb_models_clicked: self.update_limb_models,
            # view.select_and_apply_preset_clicked: self.change_limb_type,
            view.change_limb_type_clicked: self.change_limb_type,

            # PymonkFooterWidget
            view.refresh_clicked: self.update_current_asset_display,
            view.fit_view_clicked: self._graph_controller.fit_view,
            view.set_background_clicked: self.set_background_path,
            view.select_additional_anims_clicked: self.select_additional_anims,
            view.show_log_clicked: self.show_progress_dialog,

            view.print_guides_matrix_clicked:
                self._guides_controller.print_guides_matrix_dict
        })

    # region Properties
    @property
    def current_root_limb_model(self):
        models = self.root_limb_models
        if not models:
            return None
        result = models[self.model.current_root_limb_model_index]
        return result

    @property
    def current_asset(self):
        model = self.current_root_limb_model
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
        limb_model = self.asset_controller.get_last_selected_limb_model()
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

        self.view.set_asset_namespaces(self.asset_namespaces)
        self.show_view()

    @update_asset_display
    def create_asset(self):
        return super().create_asset()

    @update_asset_display
    def create_asset_guides_and_msh_grp(self):
        super().create_asset_guides_and_msh_grp()

    @update_asset_display
    def delete_asset(self):
        super().delete_asset()

    @update_asset_display
    def rename_asset(self):
        """
        Rename existing asset by setting a new name in the
        'asset_name' attribute of the 'root' LimbLoc instance in the scene.
        """
        super().rename_asset()
    @update_asset_display
    def select_and_apply_preset(self):
        """
        Apply an asset preset like biped, quadruped insect or arachnid to the
        current asset.
        """
        super().select_and_apply_preset()

    @update_asset_display
    def set_follower_limbs(self):
        self._set_follower_limbs(self.selected_limbs)

    @update_asset_display
    def set_background_path(self):
        """Set a background image file path"""
        path = self.maya_controller.get_file_path()
        self.current_asset.background_path = path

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
        super().reparent_limb(*args, **kwargs)

    def add_child_limb_on_hovered(self):
        self._add_child_limb_to_limbs(self.current_asset, self.target_limbs)

    def add_child_limb_on_selected(self):
        """ """
        self._add_child_limb_to_limbs(self.current_asset, self.selected_limbs)

    def update_current_asset_display(self):
        """
        Update both the asset label and the graph to display the latest
        state of the asset.
        """
        try:
            self._graph_controller.update_asset_display(self.current_asset)
        except Exception as e:
            traceback.print_exc()
            self.log.error(f'{e} occurred when trying to update the current '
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
        super().mirror_asset_limbs()

    @update_asset_display
    def import_asset_structure(self):
        """
        Import Asset Structure from a json file that will replace current
        limbs' configuration.
        """
        self._import_asset_structure(asset=self.current_asset)

    @undoable
    @show_error_dialog
    def mirror_limb_guides(self):
        for target_limb in self.target_limbs:
            target_limb.mirror_guides(from_side=self.from_side,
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
            self._delete_asset_guides(asset=self.current_asset)

    @update_asset_display
    def delete_asset_limbs(self):
        self._delete_asset_limbs(asset=self.current_asset)

    @undoable
    @show_error_dialog
    def add_limb_geometries_on_hovered(self):
        geometries = self.maya_controller.selected_deformables
        amount = len(geometries)
        for limb in self.target_limbs:
            add_limb_geometries(limb, geometries)
            self.message(f'Added {amount} geometries to {limb}.')

    @undoable
    @show_error_dialog
    def remove_limb_geometries_from_hovered(self):
        for limb in self.target_limbs:
            remove_limb_geometries(limb)
            self.message(f'Removed all geometries from {limb}.')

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
        self._build_asset_rig(asset=self.current_asset, rebuild=rebuild)

    @measure_elapsed_time
    @undoable
    @show_error_dialog
    def build_or_rebuild_asset_rig(self):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        self._build_or_rebuild_asset_rig(asset=self.current_asset)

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

    def _get_user_limb_settings(self):
        """
        Asks user for a Limb Type and then returns Limb Settings based on
        user's choice.
        Returns (LimbSettings):
            LimbSettings instance to create a new limb from.
        """
        build_type = self._get_user_limb_type()
        LOGGER.info(f'build_type: {build_type}')

        limb_label = self._get_limb_label_from_build_type(build_type)
        LOGGER.info(f'limb_label: {limb_label}')

        return self._get_limb_settings(build_type, limb_label)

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
        self.progress_dialog.start(asset, len(limbs))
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
            self.log.info(f'Added new Child limb {child_limb} to {limb}.')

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
