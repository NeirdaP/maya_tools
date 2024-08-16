import os
import traceback

from smks_core.logging import LOGGER, SPACE, Indent
from smks_core.maya.attributes.set import (show_items_joint_orient,
                                           set_items_rotate_order_for_anim)
from smks_core.maya.axes import show_items_local_axes, hide_items_local_axes
from smks_core.maya.decorators import undoable
from smks_core.maya.deformers.tools import MirrorFfd
from smks_core.maya.display import set_items_display_type, set_color
from smks_core.maya.nodes.xforms.joints.joints import set_draw_style
from smks_core.maya.naming import filter_name
from smks_core.maya.naming_conventions.naming_convention_controller import (
    NamingConventionController)
from smks_core.maya.rigging.create_placed_item import create_placed_items
from smks_core.maya.rigging.curve_tools import (curve_from_vertices,
                                                export_curve_scripts,
                                                import_curve_scripts)
from smks_core.maya.rigging.display import set_auto_color
from smks_core.maya.rigging.orient import reorient_items
from smks_core.maya.rigging.rig_ffd import rig_ffd
from smks_core.maya.rigging.rig_tools import rig_items
from smks_core.maya.nodes.create.dag import update_with_nurbs
from smks_core.maya.rigging.smart_create import smart_create_items, Mode
from smks_core.maya.rigging.update_item_shape import (update_items_shape,
                                                      add_shape_to_items)
from smks_core.maya.rigging.xforms import snap_items
from smks_core.maya.controllers.rigging_controller import MayaRiggingController
from smks_core.maya.selection.pymel import get_selected_items
from smks_core.maya.selection.cmds import track_select_order
from smks_core.maya.selection.pymel import (get_selected_items_of_type,
                                            select_items)
from smks_core.maya.settings import warn_symmetry
from smks_core.maya.nodes.shapes.get.pymel import get_atomic_components
from smks_core.pipe.config import DataType
from smks_core.pipe.directories import get_asset_data_directory
from smks_core.pipe.file_paths import get_default_file_path
from smks_core.python.lists import plural

from supa.lib.py_tools.features.rigging_dialog.controller.model_controller\
    import ModelController
from supa.lib.py_tools.features.rigging_dialog.view.dialogs import (
    SelectionDialog)
from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt.dialogs.confirm_dialog import ConfirmDialog
from supa.lib.py_tools.qt.dialogs.progress_dialog import ProgressDialog


class RiggingDialogController(ModelController):
    @staticmethod
    def track_select_order():
        track_select_order()

    @staticmethod
    def _get_creation_mode(selected_items):
        new_dialog = SelectionDialog(len(selected_items))
        user_choice = new_dialog.exec_()
        if not user_choice:
            LOGGER.warning('Aborted by user')
            return False
        else:
            return user_choice

    def __init__(self, model, view):
        super().__init__(model, view)

        self._naming_convention_controller = NamingConventionController(model)

        self.confirm_dialog = None
        self._view = view
        self.rigging_controller = MayaRiggingController()

        self.view.set_controller(self)
        self.view.show()

    @property
    def naming_convention_controller(self):
        return self._naming_convention_controller

    @property
    def ui_naming_convention(self):
        return self.naming_convention_controller.ui_naming_convention

    @property
    def ui_naming_convention_name(self):
        return self.naming_convention_controller.ui_naming_convention_name

    @ui_naming_convention_name.setter
    def ui_naming_convention_name(self, naming_convention_name):
        self.naming_convention_controller.ui_naming_convention_name = \
            naming_convention_name

    @property
    def view(self):
        return self._view

    def print_model(self):
        LOGGER.info('self.model: {}'.format(self.model))
        for key, value in self.model.__dict__.items():
            LOGGER.info('{}- {}: {}'.format(SPACE, key, value))

    def get_pre_filled_base_name(self):
        """Get pre filled base name."""
        # Get base_name from first selected item
        base_name = 'new_{}'.format(self.transform_type)
        # selected_transforms = self.selected_transforms
        try:
            base_name = self.selected_transforms[0]
        except Exception:
            first_selected_item = self.selected_items[0]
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

    def get_base_name(self, pre_filled_base_name=''):
        return self.view.get_base_name(pre_filled_base_name)

    def create_items(self):
        """
        Triggers a smart items creation depending on selected parameters
        and current selection
        """
        selected_items = []
        selected_transforms = []
        mode = 0
        try:
            selected_items = self.selected_items
            if selected_items:
                mode = self._get_creation_mode(selected_items)
        except Exception as e:
            LOGGER.warning(str(e))

        try:
            selected_transforms = self.selected_transforms
        except Exception as e:
            LOGGER.warning(str(e))

        smart_create_items(transform_type=self.transform_type,
                           shape_type=self.shape_type,
                           shape_preset=self.shape_preset,
                           shape_direction=self.aim_axis,
                           ref_transforms=selected_transforms,
                           selected_items=selected_items,
                           mode=mode)

    def create_multiple_items(self):
        """
        Triggers a smart items creation depending on selected parameters
        and current selection
        """
        mode = 0
        selected_items = self.selected_items
        ref_transforms = self.selected_transforms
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

    def create_from_components(self):
        if not self.transform_type:
            raise TypeError('Expected a transform_type got: {}'.format(
                self.transform_type))
        LOGGER.debug('self.transform_type: {}'.format(self.transform_type))
        LOGGER.debug('self.shape_type: {}'.format(self.shape_type))
        LOGGER.debug('self.shape_preset: {}'.format(self.shape_preset))
        LOGGER.debug('self.auto_orient: {}'.format(self.auto_orient))
        LOGGER.debug('self.aim_axis: {}'.format(self.aim_axis))
        LOGGER.debug('self.up_axis: {}'.format(self.up_axis))
        LOGGER.debug('self.auto_parent: {}'.format(self.auto_parent))
        LOGGER.debug('self.add_nulls: {}'.format(self.add_nulls))
        LOGGER.info('self.mirror_plane: {}'.format(self.mirror_plane))

        base_name = self.get_base_name(self.get_pre_filled_base_name())
        LOGGER.info('base_name: {}'.format(base_name))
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
                LOGGER.debug('Center: {} || Up: {}'.format(loop, up))

            LOGGER.info('self.show_local_axes: {}'.format(self.show_local_axes))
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
                    scale=(1, 1, 1),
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
        selected = self.selected_items
        targets = self.snap_targets
        assert selected, (f'Expected at least one selected item got: '
                          f'{selected}.')
        assert targets, f'Expected at least one snap_target, got: {targets}.'
        snap_items(items_to_snap=selected, target_items=targets)

    def set_draw_style(self, index):
        """Set Selected Joints' Draw Style."""
        LOGGER.debug('index: {}'.format(index))
        set_draw_style(self.selected_joints, index)

    def set_normal_display(self):
        """Set normal display."""
        set_items_display_type(
            self.selected_transforms, force=True,
            ignore_disabled=False, value=0)

    def set_template_display(self):
        """Set template display."""
        set_items_display_type(
            self.selected_transforms, force=True,
            ignore_disabled=False, value=1)

    def set_reference_display(self):
        """Set reference display."""
        set_items_display_type(
            self.selected_transforms, force=True,
            ignore_disabled=False, value=2)

    def show_jo(self):
        """Display Joint Orient Attributes."""
        show_items_joint_orient(self.selected_joints, True)

    def hide_jo(self):
        """Hide Joint Orient Attributes."""
        show_items_joint_orient(self.selected_joints, False)

    def show_laxis(self):
        """Display Selected Items' Local Rotation Axes."""
        show_items_local_axes(self.selected_transforms)

    def hide_laxis(self):
        """Hide Selected Items' Local Rotation Axes."""
        hide_items_local_axes(self.selected_transforms)

    def show_ro(self):
        """
        Set Selected Items' Rotation Order attribute to Visible in the
        ChannelBox and Non-Keyable.
        """
        set_items_rotate_order_for_anim(self.selected_transforms)

    @notify_user
    def select_cvs(self):
        """Select CVs."""
        selected_items = self.selected_items
        atomic_components = get_atomic_components(selected_items)
        select_items(atomic_components)

    @notify_user
    @undoable
    def update_shape_from_shape_preset(self):
        """Use selected shape preset to update selected transforms' shape."""
        selected_items = self.selected_items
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

    @notify_user
    def update_shape_from_last_selected(self):
        """Update Selected items' shapes from the last item's shape."""
        LOGGER.debug('Updating shapes...')
        selected_items = self.selected_items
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

    @notify_user
    def update_shape_from_selected_vertices(self):
        """
        Update shape from selected vertices (Selection Order Sensitive).
        TODO - Debug statiblity Issue.
        """
        raise RuntimeError('Temporarily disabled for stability issue.')
        curve_from_vertices(transform_ref=self.controller_holder.get(),
                            components_selection=self.ordered_selected_items,
                            delete_original_shapes=self.replace_shape)

    @notify_user
    def update_shape_with_locator_shape(self):
        selected_items = self.selected_items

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

    @notify_user
    def export_shape_data(self):
        """Export Shape data from selected items."""
        items_amount = len(self.selected_curves)

        self.confirm_dialog = ConfirmDialog(
            '{} items selected.\n\n'
            'Do you want to export these shapes data?'.format(items_amount))
        confirm_export = self.confirm_dialog.exec_()
        if not confirm_export:
            raise RuntimeError('Export cancelled.')

        if self.check_export_items():
            destination_file_path = get_default_file_path(scene_type='shapes')
            LOGGER.debug('destination_file_path: {}'.format(
                destination_file_path))

            # check if directory exists
            dir_name = os.path.dirname(destination_file_path)
            LOGGER.debug('dir_name: {}'.format(dir_name))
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
                        LOGGER.debug("querying '{}'...".format(query))
                        if query == 'progress':
                            queried_value = progress_dialog.value()
                        elif query == 'maximum':
                            queried_value = progress_dialog.maximum()
                        else:
                            raise RuntimeError(
                                'Non-valid query {}.'.format(query))

                        LOGGER.debug(
                            "Found: '{}'...".format(queried_value))

                        return queried_value
                    else:
                        if maximum:
                            LOGGER.debug('setting maximum...')
                            progress_dialog.setMaximum(maximum)
                        if progress:
                            LOGGER.debug(
                                'setting progress value...{}'.format(progress))
                            progress_dialog.setValue(progress)
                        if label_text:
                            LOGGER.debug(
                                'setting label_text value...{}'.format(
                                    label_text))
                            progress_dialog.setLabelText(label_text)

                if export_curve_scripts(
                        items=self.selected_curves,
                        destination_file_path=destination_file_path,
                        progress_callback=progress_callback):
                    LOGGER.debug(
                        'Successfully written animation file: \n{}... '.format(
                            destination_file_path))

    @notify_user
    def import_shape_data(self):
        """Import shape Data."""
        # Get Selected Curves
        if not self.selected_curves:
            LOGGER.error('Please select at least one nurbs item first')
            return False

        # Ask User for Action Confirmation
        items_amount = len(self.selected_curves)
        plr = plural(self.selected_curves)
        self.confirm_dialog = ConfirmDialog(f"Do you want to import shape data "
                                            f"on {items_amount} selected item"
                                            f"{plr}?")
        confirm_export = self.confirm_dialog.exec_()
        if not confirm_export:
            LOGGER.debug('Export cancelled.')
            return False

        LOGGER.debug(f"Importing shape data on {items_amount} item {plr}...")

        asset_data_directory = get_asset_data_directory()
        source_file_path = get_default_file_path(asset_data_directory,
                                                 scene_type=DataType.SHAPES)
        LOGGER.debug(f'source_file_path: {source_file_path}')

        progress_dialog = ProgressDialog('Saving animation data...')

        def progress_callback(progress=None, maximum=None, label_text=None,
                              query=None):
            if query:
                LOGGER.debug("querying '{}'...".format(query))
                if query == 'progress':
                    queried_value = progress_dialog.value()
                elif query == 'maximum':
                    queried_value = progress_dialog.maximum()
                else:
                    raise RuntimeError(f'Non-valid query {query}.')

                LOGGER.debug(f"Found: '{queried_value}'...")

                return queried_value
            else:
                if maximum:
                    LOGGER.debug('setting maximum...')
                    progress_dialog.setMaximum(maximum)
                if progress:
                    LOGGER.debug(f'setting progress value...{progress}')
                    progress_dialog.setValue(progress)
                if label_text:
                    LOGGER.debug(f'setting label_text value...{label_text}')
                    progress_dialog.setLabelText(label_text)

        import_curve_scripts(items=self.selected_curves,
                             source_file_path=source_file_path,
                             progress_callback=progress_callback)

    # Public methods ##########################################################
    @staticmethod
    def check_export_items():
        """Check Export Items."""
        return True

    @notify_user
    def rig_selected_transforms(self):
        """Rig Select transforms."""

        LOGGER.debug('Rigging {} Selected transforms...'.format(
            len(self.selected_transforms)))

        LOGGER.debug('self.selected_transforms: {}'.format(
            self.selected_transforms))
        base_name = self.base_name
        LOGGER.info('self.shape_preset: {}'.format(self.shape_preset))
        LOGGER.info('base_name: {}'.format(base_name))
        LOGGER.info('self.aim_axis: {}'.format(self.aim_axis))
        LOGGER.info('self.rig_mode: {}'.format(self.rig_mode))
        LOGGER.info('self.auto_color: {}'.format(self.auto_color))
        LOGGER.info('self: {}'.format(self))

        controllers = rig_items(
            self.selected_transforms,
            shape_preset=self.shape_preset,
            add_nulls=True,
            # base_name=base_name,
            direction=self.aim_axis,
            scale=None,
            rig_mode=self.rig_mode,
            auto_color=self.auto_color)
        LOGGER.info('controllers: {}'.format(controllers))
        # LOGGER.info('followers_dict: {}'.format(followers_dict))

    @notify_user
    def orient_selected_items(self):
        """
        aim first selected item toward second selected item with an optional
        third item as an up object
        """
        reorient_items(items=self.selected_transforms,
                       aim_axis=self.aim_axis,
                       up_axis=self.up_axis,
                       auto_up_axis=self.auto_up_axis)

    @notify_user
    def generate_items_from_ffd(self, indent=0):
        """Generate Items From Ffd."""
        ind = Indent(indent)

        pre_filled_base_name = self.selected_ffd.shortName(stripNamespace=True)
        base_name = self.get_base_name(pre_filled_base_name)

        LOGGER.debug('{}self.selected_ffd: {}'.format(
            ind.nt(1), self.selected_ffd))
        LOGGER.debug('{}self.axis: {}'.format(
            ind.nt(1), self.right_to_left_axis))
        LOGGER.debug('{}self.shape_preset: {}'.format(
            ind.nt(1), self.shape_preset))
        LOGGER.debug('{}self.add_nulls: {}'.format(ind.nt(1), self.add_nulls))
        LOGGER.debug('{}self.auto_skin: {}'.format(ind.nt(1), self.auto_skin))
        LOGGER.debug('{}self.auto_rig: {}'.format(ind.nt(1), self.auto_rig))
        LOGGER.debug('{}self.auto_color: {}'.format(
            ind.nt(1), self.auto_color))
        LOGGER.debug('{}self.rig_mode: {}'.format(ind.nt(1), self.rig_mode))
        LOGGER.debug('{}base_name: {}'.format(ind.nt(1), base_name))

        created_items = rig_ffd(self.selected_ffd,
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

    def mirror_ffd(self):
        lattices = get_selected_items_of_type('lattice')
        if lattices:
            if not len(lattices) > 1:
                LOGGER.error("Please select at least 2 lattices")
                return False

            source_lattice = lattices[0]
            for dest_lattice in lattices[1:]:
                MirrorFfd(
                    source_lattice, dest_lattice,
                    mirror_axis=self.axis_combo_box.get_axis_vec())

    def set_color(self, color_name):
        selected_items = self.selected_items
        LOGGER.info('{} items are selected.'.format(len(selected_items)))
        if selected_items:
            for item in selected_items:
                set_color(item, color_name)
            LOGGER.debug(
                "Successfully set '{}' color on {} selected items.".format(
                    color_name, len(selected_items)))
        # selection.select_items([])
        select_items([])

    def _check_inputs(self):
        LOGGER.debug('self.transform_type: {}'.format(self.transform_type))
        if not self.transform_type:
            raise RuntimeError("Please specify a transform_type first")

        # Center Selection
        def _update_loops(self):
            LOGGER.debug(
                'self.loops_selection_line: {}'.format(
                    self.loops_selection_line))
            self.loops_selection_line.setText(
                str(len(self.controller.loops_selection_seq)))

    @warn_symmetry
    def _add_loop_selection(self):
        """
        Add a new selection group.

        Which center will be the center of the created items.
        """
        self.loops_selection_seq.append(self.selected_items)
        self._update_loops()

    def _reselect_loop_selection(self):
        """Reselect each loop selection group from the stored selections."""
        i = self.reselect_loop_idx
        select_items(self.loops_selection_seq[i])
        self._update_reselect_loop_line()
        if i < len(self.loops_selection_seq) - 1:
            self.reselect_loop_idx += 1
        else:
            self.reselect_loop_idx = 0

    def _remove_last_loop_selection(self):
        """Remove last selection group from the stored selections."""
        del self.loops_selection_seq[-1]
        self._update_loops()

    def _reset_loop_selection(self):
        """Reset all previously made selections."""
        self.loops_selection_seq = []
        self._update_loops()

    @notify_user
    def create_from_loops(self):
        """Create multiple items at the loop of each provided selection."""
        self._check_inputs()
        base_name = self.base_name
        LOGGER.debug('base_name: {}'.format(base_name))
        if base_name:
            loops = self.loops_selection_seq
            ups = self.ups_selection_seq
            if len(loops) != len(ups):
                LOGGER.warning('More Centers than Ups provided.')
            max_amount = len(loops)
            if len(ups) > len(loops):
                max_amount = len(ups)

            for i in range(max_amount):
                if i in range(len(loops)):
                    loop = loops[i]
                up = ''
                if ups:
                    if i in range(len(ups)):
                        up = ups[i]
                LOGGER.debug('Center: {} || Up: {}'.format(loop, up))

            placed_items = create_placed_items(
                items=self.loops_selection_seq,
                transform_type=self.transform_type,
                shape_type=self.shape_type,
                shape_preset=self.shape_preset,
                ups=self.ups_selection_seq,
                orient=self.orient,
                auto_parent=self.parent_items,
                local_axis=self.show_local_axis,
                name=base_name,
                naming_convention=self.naming_convention,
                item_type=self.item_type,
                # suffix=self.suffix,
                mirror_plane=self.mirror_plane)

            LOGGER.debug('self.controller.auto_rig: {}'.format(self.auto_rig))
            if self.auto_rig:
                LOGGER.debug(
                    "{}Auto_rigging {} placed_items...".format(
                        SPACE, len(placed_items)))
                controllers = rig_items(
                    placed_items,
                    shape_preset=self.selected_shape,
                    add_nulls=self.add_nulls,
                    base_name=base_name,
                    direction=self.aim_axis,
                    scale=(1, 1, 1),
                    rig_mode=self.rig_mode)

                LOGGER.debug('controllers:')
                for controller in controllers:
                    LOGGER.debug(f'{SPACE}- {controller}')

                if controllers:
                    if self.auto_color:
                        LOGGER.debug('Applying auto_color ...')
                        set_auto_color(controllers)
                    return True

    @warn_symmetry
    def _add_up_selection(self):
        """
        Add a new selection group which center will be the up of the
        created items.
        """
        selected_items = get_selected_items()
        LOGGER.debug(selected_items)
        self.ups_selection_seq.append(selected_items)
        self._update_ups()

    # Up Selection
    def _update_ups(self):
        LOGGER.debug(f'self.ups_selection_line: {self.ups_selection_line}')
        self.ups_selection_line.setText(str(len(self.ups_selection_seq)))

    def _reselect_up_selection(self):
        """Reselect each up selection group from the stored selections."""
        i = self.reselect_up_idx
        select_items(self.ups_selection_seq[i])
        self._update_reselect_up_line()
        if i < len(self.ups_selection_seq) - 1:
            self.reselect_up_idx += 1
        else:
            self.reselect_up_idx = 0

    def _remove_last_up_selection(self):
        """Remove last selection group from the stored selections."""
        selected_items = get_selected_items()
        LOGGER.debug('selected_items: {}'.format(selected_items))
        del self.ups_selection_seq[-1]
        self._update_ups()

    def _reset_up_selection(self):
        """Reset all previously made selections."""
        self.ups_selection_seq = []
        self._update_ups()

    def create_nulls(self):
        return self.rigging_controller.create_nulls()

    def create_cancel_nulls(self):
        return self.rigging_controller.create_cancel_nulls()

    def add_squash(self):
        return self.rigging_controller.add_squash()
