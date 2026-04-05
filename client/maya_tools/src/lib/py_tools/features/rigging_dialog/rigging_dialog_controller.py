# ─────────────────────────────────────────────────────────────
# Standard Libraries
import os

from pymel.core.nodetypes import Transform, Joint

# ─────────────────────────────────────────────────────────────
# Core
from smks_core.src.exceptions import SelectionError
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.selection_utils import \
    get_selected_transforms
from smks_core.src.pymel.core.nodes.dag.utils import snap_items

# ─────────────────────────────────────────────────────────────
# Core - Utils
from smks_core.src.smks_utils.colors import Color
from smks_core.src.smks_utils.linguistics import plural
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.files import prepare_directory
from smks_core.src.smks_utils.maths import Vector3

# ─────────────────────────────────────────────────────────────
# Core - Pipe
from smks_core.src.pipe import (retrieve_root_data_directory_from_pipe,
                                DataType)

# ─────────────────────────────────────────────────────────────
# Core - Maya
from smks_core.src.maya.core.file_utils import get_default_file_path
from smks_core.src.maya.core.nodes.dag.shapes.color_utils import (
    set_node_outliner_color)
from smks_core.src.maya.core.nodes.utils import set_transforms_shapes_color
from smks_core.src.maya.core.nodes.naming.utils import filter_name
from smks_core.src.maya.rigging.smart_create import Mode

# ─────────────────────────────────────────────────────────────
# Core - Pymel
from smks_core.src.pymel.core.maya_build_facade import MayaBuildFacade
from smks_core.src.pymel.core.utils import (
    select_cvs,
    export_shape_data_from_selection,
    import_shape_data_from_selection,
    show_jo_on_selected_joints,
    hide_jo_on_selected_joints,
    show_laxis_on_selected_transform,
    hide_laxis_on_selected_transforms,
    show_ro_on_selected_transforms,
    set_normal_display_on_selected_transform,
    set_template_display_on_selected_transform,
    set_reference_display_on_selected_transform,
    create_curve, create_joints,
    create_both,
    create_curve_from_transforms,
    add_cancel_null_parents_to_selected_transforms)
from smks_core.src.pymel.core.nodes.dag.shapes.utils import scale_items_shapes
from smks_core.src.pymel.core.nodes.selection import (
    get_selected_items,
    get_selected_transforms as get_selected_transforms_pm,
    get_selected_items_of_type,
    get_selected_components,
    get_last_selected_ffd,
    get_selected_curves, select_items)
from smks_core.src.pymel.core.squash_rig_builder import (
    add_squash_to_selected_transforms)
from smks_core.src.pymel.core.nodes.utils import (
    add_null_parents_to_selected_transforms)

# ─────────────────────────────────────────────────────────────
# Maya - Ui
from smks_core.src.maya.ui.messages import display_hud_message

# Maya - Models
from smks_core.src.maya.models.rigging_dialog_model import RiggingDialogModel


from smks_core.src.qt.observer_pattern import connect_signals_to_slots
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.dialogs.progress_dialog import ProgressDialog
from smks_core.src.qt.signals import ItemChange

# ─────────────────────────────────────────────────────────────
# Core - User Utils
from smks_core.src.user_utils import (get_file_override_user_confirm,
                                      get_user_confirm,
                                      get_creation_mode_from_user,
                                      get_base_name_from_user)


# ─────────────────────────────────────────────────────────────
# Local Imports
from ._rig_builder_controller import RigBuilder
from .view.maya_widget import RiggingDialogMayaWidget


class RiggingDialogController:

    def __init__(self,
                 model: RiggingDialogModel,
                 view: RiggingDialogMayaWidget):
        self._model = model
        self._view = view
        self._maya_builder = MayaBuildFacade(model)
        self._rig_builder = RigBuilder(model)

        self._signal_to_slot_dict = {
            # Rigging Dialog
            view.color_clicked: self._set_selected_items_color,
            view.outliner_color_state_changed: model.set_outliner_color_state,
            view.line_width_changed: self._set_line_width,
            view.shapes_scale_changed: self._set_shapes_scale,

            # MenusLayout
            view.transform_type_changed: model.set_transform_type,
            view.shape_type_changed: model.set_shape_type,
            view.shape_preset_changed: model.set_shape_preset,
            view.aim_axis_changed: model.set_aim_axis,
            view.up_axis_changed: model.set_up_axis,
            view.rig_mode_changed: model.set_rig_mode,
            view.naming_convention_changed:
                model.set_ui_naming_convention_name,

            # ButtonsLayout
            view.create_dag_node_clicked: self._create_items,

            # ScaleAndMirrorPlaneWidget
            view.manual_scale_changed: model.set_scale,
            view.auto_scale_changed: model.set_auto_scale,
            view.mirror_plane_index_changed: model.set_mirror_plane_index,

            # UpdateShapeWidget
            view.update_shape_from_preset_clicked:
                self._update_shape_from_shape_preset,
            view.update_shape_with_locator_clicked:
                self._update_shape_with_locator_shape,
            view.update_shape_from_last_selected_clicked:
                self._update_shape_from_last_selected,
            view.update_shape_from_vertices_clicked:
                self._update_shape_from_selected_vertices,
            view.select_cvs_clicked: self._select_cvs,
            view.export_shape_data_clicked: self._export_shape_data,
            view.import_shape_data_clicked: self._import_shape_data,
            view.replace_shape_changed: model.set_replace_shape,

            # RigSelectedWidget
            view.rig_selected_transforms_clicked:
                self._rig_selected_transforms,
            view.orient_selected_items_clicked  : self._orient_selected_items,
            view.auto_up_axis_vec_changed       : model.set_auto_up_axis,
            view.create_nulls_clicked: add_null_parents_to_selected_transforms,
            view.create_cancel_nulls_clicked    :
                add_cancel_null_parents_to_selected_transforms,
            view.add_squash_clicked: add_squash_to_selected_transforms,

            # SnapItemsWidget
            view.items_to_snap_changed          : model.set_items_to_snap,
            view.snap_items_clicked             : self.snap_items,

            # DisplayWidget
            view.auto_show_local_axes_changed: model.set_auto_show_local_axes,
            view.auto_parent_changed            : model.set_auto_parent,
            view.auto_orient_changed            : model.set_auto_orient,
            view.auto_rig_changed               : model.set_auto_rig,
            view.auto_color_changed             : model.set_auto_color,
            view.show_joint_orient_clicked      : show_jo_on_selected_joints,
            view.hide_joint_orient_clicked      : hide_jo_on_selected_joints,
            view.show_local_rotation_axes_clicked:
                show_laxis_on_selected_transform,
            view.hide_local_rotation_axes_clicked:
                hide_laxis_on_selected_transforms,
            view.show_rotate_order_clicked: show_ro_on_selected_transforms,
            view.normal_display_clicked:
                set_normal_display_on_selected_transform,
            view.template_display_clicked:
                set_template_display_on_selected_transform,
            view.reference_display_clicked:
                set_reference_display_on_selected_transform,

            # CurveToolsWidget
            view.create_curve_from_rings_clicked: create_curve,
            view.create_joints_from_rings_clicked: create_joints,
            view.create_curve_and_joints_from_rings_clicked: create_both,
            view.rig_curve_clicked: self._rig_curve,

            # GenerateFromCurveWidget
            view.create_chain_from_curve_clicked:
                self._create_ik_chain_from_curve,
            view.create_curve_from_chain_clicked:
                self._create_curve_from_chain,
            view.joints_amount_changed: model.set_joints_amount,

            # GenerateFromFfdWidget
            view.auto_skin_ffd_changed: model.set_auto_skin_ffd,
            view.ffd_right_to_left_axis_changed:
                model.set_ffd_right_to_left_axis,
            view.mirror_ffd_clicked: self._mirror_ffd,
            view.generate_items_from_ffd_clicked:
                self._generate_items_from_ffd,

            # CreateFromComponentsWidget
            view.add_loop_clicked: self._add_loop,
            view.remove_loop_clicked: self._remove_last_loop,
            view.reset_loops_clicked: self._reset_loops,
            view.reselect_loop_clicked: self._reselect_loop,
            view.add_up_clicked: self._add_up,
            view.remove_up_clicked: self._remove_last_up,
            view.reset_ups_clicked: self._reset_ups,
            view.reselect_up_clicked: self._reselect_up,
            view.generate_items_from_loops_clicked:
                self._generate_items_from_loops,

            # CreateWidget
            view.ref_item_changed: self._set_ref_item,
            view.create_rivet_clicked: self._create_rivet,
            view.create_riveted_anim_clicked: self._create_riveted_anim,
            view.link_to_rivet_on_plane_clicked:
                self._link_to_rivet_on_plane,
            view.cancel_null_state_changed: model.set_cancel_null,
        }
        connect_signals_to_slots(self._signal_to_slot_dict)

        # Initialize View from model
        view.set_transform_type_index(model.transform_type_index)
        view.set_shape_type_index(model.shape_type_index)
        view.set_shape_preset_index(model.shape_preset_index)
        view.set_aim_axis_index(model.aim_axis_index)
        view.set_up_axis_index(model.up_axis_index)
        view.set_rig_mode_index(model.rig_mode_index)
        view.set_naming_convention_index(model.ui_naming_convention_name_index)
        view.set_mirror_plane_index(model.mirror_plane_index)

        view.set_auto_show_local_axes(model.auto_show_local_axes)
        view.set_auto_parent(model.auto_parent)
        view.set_auto_orient(model.auto_orient)
        view.set_auto_rig(model.auto_rig)
        view.set_auto_color(model.auto_color)

    # region Properties
    @property
    def asset_data_directory(self):
        return retrieve_root_data_directory_from_pipe()

    @property
    def selected_items(self):
        return get_selected_items()

    @property
    def selected_transforms(self) -> list[Transform, Joint]:
        return get_selected_transforms_pm()

    @property
    def selected_transform_names(self) -> list[str]:
        return get_selected_transforms()

    @property
    def selected_transform(self):
        selected_transforms = self.selected_transforms
        amount = len(selected_transforms)
        if amount > 1:
            raise SelectionError('Expected exactly 1 transform selected, '
                                 f'got {amount}: {selected_transforms}.')
        return selected_transforms[0]

    @property
    def selected_lattices(self):
        return get_selected_items_of_type(MayaShapeType.LATTICE)

    @property
    def selected_components(self):
        return get_selected_components()

    @property
    def last_selected_ffd(self):
        return get_last_selected_ffd()

    @property
    def selected_curves(self):
        return get_selected_curves()
    # endregion

    # region Public Methods
    def run(self):
        self._view.show()
    # endregion

    # region Private Methods
    @show_error_dialog
    def _create_items(self):
        selected_items = self.selected_items
        ref_transforms = self.selected_transforms

        if selected_items:
            mode = get_creation_mode_from_user(selected_items)
            if mode is None:
                LOGGER.info('Canceled by User')
                display_hud_message('Canceled by User')
                return
        else:
            mode = Mode.IGNORE_SELECTION_MATRICES

        LOGGER.info(f'mode: {mode}')
        LOGGER.info(f'items: {selected_items}')
        LOGGER.info(f'ref_transforms: {ref_transforms}')
        self._maya_builder.create_items(mode, selected_items, ref_transforms)

    @show_error_dialog
    def _update_shape_from_shape_preset(self):
        """Use selected shape preset to update selected transforms' shape."""
        items = get_selected_items()
        self._maya_builder.update_shape_from_shape_preset(items)
        select_items(items, replace=True)

    @show_error_dialog
    def _update_shape_with_locator_shape(self):
        self._maya_builder.update_shape_with_locator_shape(
                self.selected_transforms)

    @show_error_dialog
    def _update_shape_from_last_selected(self):
        self._maya_builder.update_shape_from_last_selected(
                self.selected_transforms)

    @show_error_dialog
    def _update_shape_from_selected_vertices(self):
        self._maya_builder.update_shape_from_selected_vertices()

    @show_error_dialog
    def _select_cvs(self):
        select_cvs()

    @show_error_dialog
    def _export_shape_data(self):
        items_amount = len(self.selected_curves)
        message = (f'{items_amount} items selected.\n\nDo you want to export '
                   f'these shapes data?')
        get_user_confirm(message)

        if not self._model.check_export_items:  # TODO - remove or implement
            return False

        destination_file_path = get_default_file_path(
                asset_data_directory=self.asset_data_directory,
                scene_type=DataType.ANIMS_SHAPE)
        LOGGER.debug(f'destination_file_path: {destination_file_path}')

        # check if directory exists
        dir_name = os.path.dirname(destination_file_path)
        prepare_directory(dir_name)

        if os.path.isfile(destination_file_path):
            get_file_override_user_confirm(destination_file_path)

        progress_dialog = ProgressDialog('Saving animation data...')
        def progress_callback(progress=None, maximum=None, label_text=None,
                              query=None):
            if query:
                if query == 'progress':
                    queried_value = progress_dialog.value()
                elif query == 'maximum':
                    queried_value = progress_dialog.maximum()
                else:
                    raise RuntimeError(f'Non-valid query {query}.')
                return queried_value
            else:
                if maximum:
                    progress_dialog.setMaximum(maximum)
                if progress:
                    progress_dialog.setValue(progress)
                if label_text:
                    progress_dialog.setLabelText(label_text)
        export_shape_data_from_selection(destination_file_path,
                                         progress_callback)

    @show_error_dialog
    def _import_shape_data(self):
        """Import shape Data."""
        # Get Selected Curves
        selected_curves = get_selected_curves()
        if not selected_curves:
            LOGGER.error('Please select at least one nurbs item first')
            return False

        # Ask User for Action Confirmation
        items_amount = len(selected_curves)
        plr = plural(selected_curves)
        message = (f'Do you want to import shape data on {items_amount} '
                   f'selected item {plr}?')
        get_user_confirm(message)

        source_file_path = get_default_file_path(
                self.asset_data_directory, scene_type=DataType.ANIMS_SHAPE)

        progress_dialog = ProgressDialog('Saving animation data...')
        def progress_callback(progress=None, maximum=None, label_text=None,
                              query=None):
            if query:
                if query == 'progress':
                    queried_value = progress_dialog.value()
                elif query == 'maximum':
                    queried_value = progress_dialog.maximum()
                else:
                    raise RuntimeError(f'Non-valid query {query}.')
                return queried_value
            else:
                if maximum:
                    progress_dialog.setMaximum(maximum)
                if progress:
                    progress_dialog.setValue(progress)
                if label_text:
                    progress_dialog.setLabelText(label_text)
        import_shape_data_from_selection(source_file_path, progress_callback)

    @show_error_dialog
    def _rig_selected_transforms(self):
        self._maya_builder.rig_transforms(self.selected_transforms)

    @show_error_dialog
    def _orient_selected_items(self):
        self._maya_builder.orient_transforms(self.selected_transforms)

    @show_error_dialog
    def _rig_curve(self):
        base_name = get_base_name_from_user(parent=self._view)
        self._maya_builder.rig_curves(self.selected_curves, base_name)

    @show_error_dialog
    def _create_ik_chain_from_curve(self):
        self._maya_builder.create_ik_chain_from_curve(self.selected_curves)

    @show_error_dialog
    def _create_curve_from_chain(self):
        selected_transforms = self.selected_transforms
        LOGGER.debug(f'creating a {len(selected_transforms)} points curve')
        create_curve_from_transforms(selected_transforms)

    @show_error_dialog
    def _mirror_ffd(self):
        self._maya_builder.mirror_ffd(self.selected_lattices)

    @show_error_dialog
    def _generate_items_from_ffd(self):
        """Generate Items From Ffd."""
        last_selected_ffd = self.last_selected_ffd
        ffd_name = last_selected_ffd.shortName(stripNamespace=True)
        base_name = get_base_name_from_user(prefilled_name=ffd_name,
                                            parent=self._view)
        self._maya_builder.generate_items_from_ffd(last_selected_ffd,
                                                   base_name)

    def _add_loop(self):
        length = self._model.add_loop(self.selected_components)
        self._view.set_loop_length(length)

    def _add_up(self):
        length = self._model.add_up(self.selected_components)
        self._view.set_up_length(length)

    def _remove_last_loop(self):
        length = self._model.remove_last_loop()
        self._view.set_loop_length(length)

    def _remove_last_up(self):
        length = self._model.remove_last_up()
        self._view.set_up_length(length)

    def _reset_loops(self):
        length = self._model.reset_loops()
        self._view.set_loop_length(length)

        index = self._model.reset_loop_select_index()
        self._view.set_loop_select_index(index)

    def _reset_ups(self):
        length = self._model.reset_ups()
        self._view.set_up_length(length)

        index = self._model.reset_up_select_index()
        self._view.set_up_select_index(index)

    def _reselect_loop(self):
        index = self._model.loops_select_index
        select_items(self._model.loops[index])
        self._view.set_loop_select_index(index)
        self._model.increment_loops_select_index()

    def _reselect_up(self):
        index = self._model.ups_select_index
        select_items(self._model.ups[index])
        self._view.set_up_select_index(index)
        self._model.increment_ups_select_index()

    def _get_pre_filled_base_name(self):
        """Get pre-filled base name from selected items and transform type."""
        # Get base_name from first selected item
        base_name = f'new_{self._model.transform_type}'
        # selected_transforms = self.selected_transforms

        selected_items = get_selected_items()
        if selected_items:
            try:
                base_name = get_selected_transforms_pm()[0]
            except Exception:
                first_selected_item = selected_items[0]
                # Assuming that first_selected_item is a component
                shape = first_selected_item.node()
                # Get transform from shape
                base_name = shape.getParent()
        base_name = filter_name(base_name, show_namespace=False,
                                search_replace={'_msh': '', '_geo': ''})
        return base_name

    @show_error_dialog
    def _generate_items_from_loops(self):
        prefilled_name = self._get_pre_filled_base_name()
        base_name = get_base_name_from_user(prefilled_name=prefilled_name,
                                            parent=self._view)
        self._maya_builder.create_from_components(base_name)

    def _set_selected_items_color(self, color: Color):
        selected_transforms = [_.name(long=True) for _ in
                               self.selected_transforms]
        set_transforms_shapes_color(selected_transforms, color)

        if self._model.outliner_color_state:
            set_node_outliner_color(selected_transforms, color)

    def _set_shapes_scale(self, scale: Vector3):
        scale_items_shapes(self.selected_transforms, scale)

    def _set_ref_item(self, item_change: ItemChange):
        item = item_change.value
        self._model.set_ref_item(item)

    @show_error_dialog
    def _create_rivet(self):
        self._rig_builder.create_rivet()

    def _create_riveted_anim(self):
        self._rig_builder.create_riveted_controller()

    def _link_to_rivet_on_plane(self):
        self._rig_builder.link_to_rivet_on_plane()

    @show_error_dialog
    def snap_items(self):
        LOGGER.info(f"Snapping items...")
        LOGGER.info(f"{self._model.items_to_snap=}")
        LOGGER.info(f"{self.selected_items=}")
        snap_items(self._model.items_to_snap, self.selected_items)

    def _set_line_width(self, width: float):
        self._maya_builder.set_line_width(self.selected_transform_names, width)
    # endregion
