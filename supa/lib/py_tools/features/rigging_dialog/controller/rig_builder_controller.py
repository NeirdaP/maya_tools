import os
import traceback

from smks_core.src.logging import LOGGER, SPACE, get_
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.display import set_items_display_type
from smks_core.src.maya.nodes.shapes.colors.utils import set_color
from smks_core.src.maya.nodes.naming.utils import filter_name
from smks_core.src.maya.naming_conventions.naming_convention_controller import(
    NamingConventionController)
from smks_core.src.maya.nodes.attributes.set.pymel import (
    show_items_joint_orient, set_items_rotate_order_for_anim)
from smks_core.src.maya.nodes.dag.create import update_with_nurbs
from smks_core.src.maya.nodes.deformers.tools import MirrorFfd

from smks_core.src.maya.nodes.xforms.local_rotation_axes import (
    show_items_local_axes, hide_items_local_axes)
from smks_core.src.maya.nodes.xforms.joints.joints import set_draw_style

from smks_core.src.maya.rigging.create_placed_item import create_placed_items
from smks_core.src.maya.rigging.curve_tools import (curve_from_vertices,
                                                    export_curve_scripts,
                                                    import_curve_scripts,
                                                    create_curve_from_transforms)
from smks_core.src.maya.rigging.display import set_auto_color
from smks_core.src.maya.rigging.orient import reorient_items
from smks_core.src.maya.rigging.rig_ffd import rig_ffd
from smks_core.src.maya.rigging.rig_ik_chain import create_ik_chain_from_curve
from smks_core.src.maya.rigging.utils import rig_items, rig_curve
from smks_core.src.maya.rigging.rivet import create_rivet
from smks_core.src.maya.rigging.rivet_on_plane import parent_to_rivet_on_plane
from smks_core.src.maya.rigging.riveted_controllers import (
    create_riveted_controllers)
from smks_core.src.maya.rigging.smart_create import smart_create_items, Mode
from smks_core.src.maya.rigging.update_item_shape import (update_items_shape,
                                                          add_shape_to_items)
from smks_core.src.maya.rigging.xforms import snap_items
from smks_core.src.maya.models.rigging_model import (
    MayaRiggingModel)
from smks_core.src.maya.selection.pymel import (get_selected_items_of_type,
                                                select_items,
                                                get_selected_items,
                                                get_selected_transforms,
                                                get_selected_joints,
                                                get_selected_curves,
                                                get_last_selected_ffd,
                                                get_selected_edges)
from smks_core.src.maya.nodes.shapes.get.pymel import (get_atomic_components,
                                                       get_ring_centers)
from smks_core.src.linguistics.english.morphology.plural import plural
from smks_core.src.pipe.config import DataType
from smks_core.src.pipe.directories import get_asset_data_directory
from smks_core.src.pipe.file_paths import get_default_file_path

from supa.lib.py_tools.features.rigging_dialog.controller.model_controller\
    import ModelController
from supa.lib.py_tools.features.rigging_dialog.view.dialogs import (
    SelectionDialog, RiggingNameInputDialog, ResizeDialog)
from supa.lib.py_tools.qt.decorators import show_error_dialog
from supa.lib.py_tools.qt.dialogs.color_dialog import ColorDialog
from supa.lib.py_tools.qt.dialogs.confirm_dialog import ConfirmDialog
from supa.lib.py_tools.qt.dialogs.progress_dialog import ProgressDialog

from supa.lib.py_tools.qt.input_dialogs.name_input_dialog import (
    NameInputDialog)


class RigBuilderController(ModelController):
    def __init__(self, model):
        super().__init__(model)

        self._naming_convention_controller = NamingConventionController(model)
        self._rigging_controller = MayaRiggingModel()

        self.confirm_dialog = None
        self._view = None
        self.shapes_scale_dialog = ResizeDialog(self.view)
        self.shapes_color_dialog = ColorDialog(self.view)

    # region Properties
    @property
    def naming_convention_controller(self) -> NamingConventionController:
        return self._naming_convention_controller

    @property
    def ui_naming_convention(self):
        return self.naming_convention_controller.ui_naming_convention

    @property
    def rigging_controller(self) -> MayaRiggingModel:
        return self._rigging_controller

    @property
    def view(self):
        return self._view

    @property
    def asset_data_directory(self):
        return get_asset_data_directory()  # endregion

    # region Static Methods
    @staticmethod
    def _get_creation_mode(selected_items):
        new_dialog = SelectionDialog(len(selected_items))

        user_choice = new_dialog.exec_()
        if not user_choice:
            LOGGER.warning('Aborted by user')
            return False
        else:
            return user_choice


    @staticmethod
    def create_curve():
        """Create Curve."""
        get_ring_centers(c=1, j=0)

    @staticmethod
    def create_joints():
        """Create Joints."""
        get_ring_centers(c=0, j=1)

    @staticmethod
    def create_both():
        """Create Both."""
        get_ring_centers(c=1, j=1)
    # endregion

    def _create_ik_chain_from_curve(self):
        """
        Create Ik Chain From Curve.

        Creates a complete ik spline rig from a single curve,
        using any given amount of joints.
        """
        if self.joints_amount < 1:
            raise RuntimeError("Please provide a positive amount.")

        curves = get_selected_curves()
        LOGGER.debug(f'curves: {curves}')
        if not curves:
            raise RuntimeError("Please selected a Nurbs curve.")

        LOGGER.debug(f'creating a {self.joints_amount} joints chain')
        create_ik_chain_from_curve(int(self.joints_amount),
                                   curve=curves[0], up_object=self.up_object,
                                   radius=self.joints_radius)

    @staticmethod
    def _create_curve_from_chain():
        """Create Linear Curve From selected Joint Chain."""
        selected_transforms = get_selected_transforms()
        LOGGER.debug(f'creating a {len(selected_transforms)} points curve')
        create_curve_from_transforms(selected_transforms)

    @undoable
    def _rig_curve(self):
        LOGGER.info(f'self.rig_mode: {self.rig_mode}')
        selected_curves = get_selected_curves()
        if selected_curves:
            for curve in selected_curves:
                rig_curve(curve,
                          shape_preset=self.shape_preset,
                          add_nulls=self.add_nulls,
                          base_name=self.get_base_name(),
                          direction=self.aim_axis,
                          scale=self.scale,
                          rig_mode=self.rig_mode,
                          auto_color=self.auto_color,
                          naming_convention=self.ui_naming_convention)


    def set_shapes_color(self):
        self.shapes_color_dialog.exec_()

    def set_shapes_scale(self):
        self.shapes_scale_dialog.show()

    def get_pre_filled_base_name(self):
        """Get pre-filled base name."""
        # Get base_name from first selected item
        base_name = f'new_{self.transform_type}'
        # selected_transforms = self.selected_transforms

        selected_items = get_selected_items()
        if selected_items:
            try:
                base_name = get_selected_transforms()[0]
            except Exception:
                first_selected_item = selected_items[0]
                # Assuming that first_selected_item is a component
                shape = first_selected_item.node()
                # Get transform from shape
                base_name = shape.getParent()
        base_name = filter_name(base_name, show_namespace=False,
                                search_replace={'_msh': '', '_geo': ''})
        return base_name

    def get_item_type(self):
        if self.transform_type and not self.shape_type:
            return self.transform_type
        elif self.shape_type:
            if self.shape_type == 'nurbsCurve':
                return 'controller'
            else:
                return self.shape_type
        else:
            return None

    def get_base_name(self, prefilled_name: str=None) -> str:
        """
        Create a NameInputDialog instance to ask user a name input and
        returns it.
        Args:
            prefilled_name: prefilled name to put in the text line

        Returns:
            name str

        Raises:
            RuntimeError: if user does not validate their input.
        """
        name_dialog = RiggingNameInputDialog(prefilled_name, parent=self.view)
        if name_dialog.exec_():
            return name_dialog.textValue()
        raise RuntimeError('Cancelled by user.')

    @show_error_dialog
    def create_items(self):
        """
        Triggers a smart items creation depending on selected parameters
        and current selection
        """
        selected_items = []
        selected_transforms = []
        mode = 0
        try:
            selected_items = get_selected_items()
            if selected_items:
                mode = self._get_creation_mode(selected_items)
        except Exception as e:
            LOGGER.warning(str(e))

        try:
            selected_transforms = get_selected_transforms()
        except Exception as e:
            LOGGER.warning(str(e))

        smart_create_items(transform_type=self.transform_type,
                           shape_type=self.shape_type,
                           shape_preset=self.shape_preset,
                           shape_direction=self.aim_axis,
                           ref_transforms=selected_transforms,
                           selected_items=selected_items,
                           mode=mode)

    @show_error_dialog
    def create_multiple_items(self):
        """
        Triggers a smart items creation depending on selected parameters
        and current selection
        """
        mode = 0
        selected_items = get_selected_items()
        ref_transforms = get_selected_transforms()
        if selected_items:
            mode = self._get_creation_mode(selected_items)
            if mode == Mode.CREATE_FOR_EACH_MATRICES:
                ref_transforms = None


        for item in selected_items:
            smart_create_items(transform_type=self.transform_type,
                               shape_type=self.shape_type,
                               shape_preset=self.shape_preset,
                               shape_direction=self.aim_axis,
                               ref_transforms=ref_transforms,
                               selected_items=[item],
                               mode=mode)

    def create_rivet(self):
        """Create an item that will stick between two given edges."""
        self.set_edges(get_selected_edges())
        LOGGER.debug(f'{get_(1)}self.edges: {self.edges}')
        LOGGER.debug(f'{get_(1)}self.item_ref_position: '
                     f'{self.item_ref_position}')

        name_dialog = NameInputDialog(parent=self)
        if not name_dialog.exec_():
            raise RuntimeError('Aborted by user.')
        LOGGER.debug('Creating rivet...')
        create_rivet(edges=self.edges, transform_type=self.transform_type,
                     shape_type=self.shape_type,
                     shape_preset=self.shape_preset,
                     shape_direction=self.aim_axis,
                     item_ref_position=self.item_ref_position,
                     check_twist=self.check_twist,
                     name=name_dialog.textValue(),
                     delete_tmp_curves=self.delete_tmp_curves,
                     rivet_suffix=self.rivet_suffix)

    def create_riveted_controller(self):
        """
        Riveted Controller.

        Create a simple hierarchy (with an optional cancel null) that will
        stick between two given edges.
        """
        self.set_edges(get_selected_edges())
        LOGGER.debug('Creating riveted controller...')
        name_dialog = NameInputDialog(parent=self)

        if not name_dialog.exec_():
            raise RuntimeError('Aborted by user.')
        create_riveted_controllers(edges=self.edges,
                                   transform_type=self.transform_type,
                                   shape_type=self.shape_type,
                                   shape_preset=self.shape_preset,
                                   shape_direction=self.aim_axis,
                                   item_ref_position=self.ref_item,
                                   core_name=name_dialog.textValue(),
                                   cancel_null=self.cancel_null)

    def parent_to_rivet_on_plane(self):
        """
        Parent selected transforms to rivets on plane.
        Returns:

        """
        xforms = [str(_) for _ in get_selected_transforms()]
        return parent_to_rivet_on_plane(self.aim_axis, xforms)


    @undoable
    @show_error_dialog
    def create_from_components(self):
        if not self.transform_type:
            raise ValueError(f'Expected a transform_type got: '
                             f'{self.transform_type}')

        base_name = self.get_base_name(self.get_pre_filled_base_name())
        LOGGER.info(f'base_name: {base_name}')
        if base_name:
            loops = self.center_selection_seq
            ups = self.ups_selection_seq
            if len(loops) != len(ups):
                LOGGER.warning('More Centers than Ups provided.')
            max_amount = len(loops)
            if len(ups) > len(loops):
                max_amount = len(ups)

            for i in range(max_amount):
                loop = '?'
                if i in range(len(loops)):
                    loop = loops[i]
                up = ''
                if ups:
                    if i in range(len(ups)):
                        up = ups[i]
                LOGGER.debug(f'Center: {loop} || Up: {up}')

            LOGGER.info(f'self.show_local_axes: {self.show_local_axes}')
            placed_items = create_placed_items(
                items=self.center_selection_seq,
                transform_type=self.transform_type,
                shape_type=self.shape_type,
                shape_preset=self.shape_preset,
                ups=self.ups_selection_seq,
                orient=self.auto_orient,
                aim_axis=self.aim_axis,
                up_axis=self.up_axis,
                auto_parent=self.auto_parent,
                local_axis=self.show_local_axes,
                name=base_name,
                item_type=self.get_item_type(),
                # suffix=self.suffix,
                mirror_plane=self.mirror_plane,
                naming_convention=self.ui_naming_convention,
            )

            LOGGER.debug(f'self.controller.auto_rig: {self.auto_rig}')
            if self.auto_rig:
                LOGGER.debug(f"{SPACE}Auto_rigging {len(placed_items)} "
                             f"placed_items...")
                controllers = rig_items(
                    placed_items,
                    shape_preset=self.shape_preset,
                    add_nulls=self.add_nulls,
                    # base_name=base_name,
                    direction=self.aim_axis,
                    scale=1,
                    rig_mode=self.rig_mode,
                    auto_color=self.auto_color,
                    naming_convention=self.ui_naming_convention,
                    reparent=True)

                LOGGER.debug('controllers:')
                for controller in controllers:
                    LOGGER.debug(f'{SPACE}- {controller}')

                if controllers:
                    if self.auto_color:
                        LOGGER.debug('Applying auto_color ...')
                        set_auto_color(controllers)
                    return True

    def snap_items(self):
        selected = get_selected_items()
        targets = self.snap_targets
        assert selected, (f'Expected at least one selected item got: '
                          f'{selected}.')
        assert targets, f'Expected at least one snap_target, got: {targets}.'
        snap_items(items_to_snap=selected, target_items=targets)

    @staticmethod
    def set_draw_style(index):
        """Set Selected Joints' Draw Style."""
        LOGGER.debug('index: {}'.format(index))
        set_draw_style(get_selected_joints(), index)

    @staticmethod
    def set_normal_display():
        """Set normal display."""
        set_items_display_type(get_selected_transforms(), force=True,
                               ignore_disabled=False, value=0)

    @staticmethod
    def set_template_display():
        """Set template display."""
        set_items_display_type(get_selected_transforms(), force=True,
                               ignore_disabled=False, value=1)

    @staticmethod
    def set_reference_display():
        """Set reference display."""
        set_items_display_type(get_selected_transforms(), force=True,
                               ignore_disabled=False, value=2)

    @staticmethod
    def show_jo():
        """Display Joint Orient Attributes."""
        show_items_joint_orient(get_selected_joints(), True)

    @staticmethod
    def hide_jo():
        """Hide Joint Orient Attributes."""
        show_items_joint_orient(get_selected_joints(), False)

    @staticmethod
    def show_laxis():
        """Display Selected Items' Local Rotation Axes."""
        show_items_local_axes(get_selected_transforms())

    @staticmethod
    def hide_laxis():
        """Hide Selected Items' Local Rotation Axes."""
        hide_items_local_axes(get_selected_transforms())

    @staticmethod
    def show_ro():
        """
        Set Selected Items' Rotation Order attribute to Visible in the
        ChannelBox and Non-Keyable.
        """
        set_items_rotate_order_for_anim(get_selected_transforms())

    @show_error_dialog
    def select_cvs(self):
        """Select CVs."""
        selected_items = get_selected_items()
        atomic_components = get_atomic_components(selected_items)
        select_items(atomic_components)

    @show_error_dialog
    @undoable
    def update_shape_from_shape_preset(self):
        """Use selected shape preset to update selected transforms' shape."""
        selected_items = get_selected_items()
        results = update_with_nurbs(
            selected_items,
            replace=self.replace_shape,
            naming_convention=self.ui_naming_convention,
            scale=self.scale_vec,
            shape_direction=self.aim_axis,
            shape_preset=self.shape_preset
        )
        select_items(selected_items, replace=True)
        return results

    @show_error_dialog
    def update_shape_from_last_selected(self):
        """Update Selected items' shapes from the last item's shape."""
        LOGGER.debug('Updating shapes...')
        selected_items = get_selected_items()
        if not selected_items:
            LOGGER.error('Select at least one item first.')
            return False
        items = selected_items
        shape_ref_item = selected_items[-1]
        if len(selected_items) > 1:
            items = selected_items[:-1]

        LOGGER.debug('items: {}'.format(items))
        LOGGER.debug('shape_ref_item: {}'.format(shape_ref_item))
        update_items_shape(items, shape_ref_item,
                           replace_shape=self.replace_shape,
                           scale=self.scale_vec)

    @show_error_dialog
    def update_shape_from_selected_vertices(self):
        """
        Update shape from selected vertices (Selection Order Sensitive).
        TODO - Debug statiblity Issue.
        """
        raise RuntimeError('Temporarily disabled for stability issue.')
        curve_from_vertices(transform_ref=self.controller_holder.get(),
                            components_selection=get_ordered_selected_items(),
                            delete_original_shapes=self.replace_shape)

    @show_error_dialog
    def update_shape_with_locator_shape(self):
        selected_items = get_selected_items()

        raise NotImplementedError(
            'Please use a different function than deprecated '
            'smks_core.rigging.create.create_items()')
        # ref_shape_item = create.create_items(
        #     transform_type=DEFAULT_TRANSFORM_TYPE,
        #     shape_type='locator',
        #     shape_preset=None,
        #     shape_direction=None,
        # )
        ref_shape_item = None
        LOGGER.debug('Created item: {}'.format(ref_shape_item))

        try:
            add_shape_to_items(selected_items, ref_shape_item,
                               replace_shape=self.replace_shape)
            select_items(selected_items, replace=True)
        except Exception as e:
            traceback.print_exc()
            LOGGER.error(e)

    @show_error_dialog
    def export_shape_data(self):
        """Export Shape data from selected items."""
        items_amount = len(get_selected_curves())

        self.confirm_dialog = ConfirmDialog(f'{items_amount} items selected.'
                                            f'\n\nDo you want to export these '
                                            f'shapes data?')
        confirm_export = self.confirm_dialog.exec_()
        if not confirm_export:
            raise RuntimeError('Export cancelled.')

        if self.check_export_items():
            destination_file_path = get_default_file_path(
                    asset_data_directory=self.asset_data_directory,
                    scene_type=DataType.ANIMS_SHAPE)
            LOGGER.debug(f'destination_file_path: {destination_file_path}')

            # check if directory exists
            dir_name = os.path.dirname(destination_file_path)
            if not os.path.isdir(dir_name):
                LOGGER.warning('Directory does not exist! Creating it...')
                os.mkdir(dir_name)

            # Save animation as a json file
            save = 1
            if os.path.isfile(destination_file_path):
                self.confirm_dialog = ConfirmDialog(
                    "destination_file_path already exists:\n{}\n\nDo  you "
                    "want to override it?".format(destination_file_path))

                override = self.confirm_dialog.exec_()
                if not override:
                    save = 0
                    LOGGER.debug('Export cancelled by User.')

            if save:
                progress_dialog = ProgressDialog('Saving animation data...')

                def progress_callback(progress=None, maximum=None,
                                      label_text=None, query=None):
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

                if export_curve_scripts(
                        items=get_selected_curves(),
                        destination_file_path=destination_file_path,
                        progress_callback=progress_callback):
                    return True

    @show_error_dialog
    def import_shape_data(self):
        """Import shape Data."""
        # Get Selected Curves
        selected_curves = get_selected_curves()
        if not selected_curves:
            LOGGER.error('Please select at least one nurbs item first')
            return False

        # Ask User for Action Confirmation
        items_amount = len(selected_curves)
        plr = plural(selected_curves)
        self.confirm_dialog = ConfirmDialog(f"Do you want to import shape "
                                            f"data on {items_amount} selected "
                                            f"item {plr}?")
        confirm_export = self.confirm_dialog.exec_()
        if not confirm_export:
            return False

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

        import_curve_scripts(items=get_selected_curves(),
                             source_file_path=source_file_path,
                             progress_callback=progress_callback)

    # Public methods ##########################################################
    @staticmethod
    def check_export_items():
        """Check Export Items."""
        return True

    @show_error_dialog
    def rig_selected_transforms(self):
        """Rig Select transforms."""
        base_name = self.get_base_name()
        rig_items(get_selected_transforms(),
                  shape_preset=self.shape_preset,
                  add_nulls=True,
                  # base_name=base_name,
                  direction=self.aim_axis,
                  scale=None,
                  rig_mode=self.rig_mode,
                  auto_color=self.auto_color)

    @show_error_dialog
    def orient_selected_items(self):
        """
        aim first selected item toward second selected item with an optional
        third item as an up object
        """
        reorient_items(items=get_selected_transforms(),
                       aim_axis=self.aim_axis,
                       up_axis=self.up_axis,
                       auto_up_axis=self.auto_up_axis)

    @show_error_dialog
    def generate_items_from_ffd(self, indent=0):
        """Generate Items From Ffd."""
        pre_filled_base_name = get_last_selected_ffd().shortName(
                stripNamespace=True)
        base_name = self.get_base_name(pre_filled_base_name)
        created_items = rig_ffd(get_last_selected_ffd(),
                                axis=self.right_to_left_axis,
                                shape_aspect=self.shape_preset,
                                add_nulls=self.add_nulls,
                                auto_skin=self.auto_skin,
                                auto_rig=self.auto_rig,
                                auto_color=self.auto_color,
                                rig_mode=self.rig_mode,
                                base_name=base_name)
        if not created_items:
            raise RuntimeError('No items created during rig_ffd!')

    @staticmethod
    def set_color(color_name):
        LOGGER.info(f'color_name: {color_name}')
        for item in get_selected_transforms():
            set_color(str(item), color_name)

    def mirror_ffd(self):
        lattices = get_selected_items_of_type('lattice')
        if lattices:
            if not len(lattices) > 1:
                LOGGER.error("Please select at least 2 lattices")
                return False

            source_lattice = lattices[0]
            for dest_lattice in lattices[1:]:
                MirrorFfd(source_lattice, dest_lattice,
                          mirror_axis=self.aim_axis)

    def create_nulls(self):
        return self.rigging_controller.create_nulls()

    def create_cancel_nulls(self):
        return self.rigging_controller.create_cancel_nulls()

    def add_squash(self):
        return self.rigging_controller.add_squash()
