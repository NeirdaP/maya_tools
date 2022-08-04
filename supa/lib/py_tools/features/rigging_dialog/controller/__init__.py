from smks_core.logging import LOGGER, SPACE
from smks_core.utils.maya import naming
from smks_core.rigging import create_placed_item
from smks_core.rigging.display import set_auto_color
from smks_core.rigging.rig_tools import rig_items

from smks_core.utils.maya import attributes, axes, display, joints

from smks_core.rigging.xforms import snap_items
from .model_controller import ModelController


class RiggingDialogController(ModelController):

    def __init__(self, model, view):
        super(RiggingDialogController, self).__init__(model)

        self._view = view

        self.view.set_controller(self)
        self.view.show()

    @property
    def view(self):
        return self._view

    def print_model(self):
        LOGGER.info('self.model: {}'.format(self.model))
        for key, value in self.model.__dict__.iteritems():
            LOGGER.info('{}- {}: {}'.format(SPACE, key, value))

    def get_pre_filled_base_name(self):
        """Get pre filled base name."""
        # Get base_name from first selected item
        base_name = 'new_{}'.format(self.transform_type)
        selected_transforms = self.selected_transforms
        if selected_transforms:
            base_name = selected_transforms[0]
        base_name = naming.filter_name(
            base_name,
            show_namespace=False,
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

    def get_base_name(self):
        return self.view.get_base_name(self.get_pre_filled_base_name())

    def create_from_components(self):
        if not self.transform_type:
            raise TypeError('Expected a transform_type got: {}'.format(
                self.transform_type))
        LOGGER.info('self.transform_type: {}'.format(self.transform_type))
        LOGGER.info('self.shape_type: {}'.format(self.shape_type))
        LOGGER.info('self.shape_preset: {}'.format(self.shape_preset))
        LOGGER.info('self.auto_orient: {}'.format(self.auto_orient))
        LOGGER.info('self.aim_axis: {}'.format(self.aim_axis))
        LOGGER.info('self.up_axis: {}'.format(self.up_axis))
        LOGGER.info('self.auto_parent: {}'.format(self.auto_parent))

        base_name = self.get_base_name()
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
            placed_items = create_placed_item.create_placed_items(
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
                naming_convention=self.naming_convention,
                item_type=self.get_item_type(),
                # suffix=self.suffix,
                mirror_plane=self.mirror_plane)

            LOGGER.debug('self.controller.auto_rig: {}'.format(self.auto_rig))
            if self.auto_rig:
                LOGGER.debug("{}Auto_rigging {} placed_items...".format(
                    SPACE, len(placed_items)))
                controllers = rig_items(
                    placed_items,
                    shape_preset=self.shape_preset,
                    add_nulls=self.add_nulls,
                    base_name=base_name,
                    direction=self.shape_direction,
                    scale=(1, 1, 1),
                    rig_mode=self.rig_mode)

                LOGGER.debug('controllers:')
                for controller in controllers:
                    LOGGER.debug('{}- {}'.format(SPACE, controller))

                if controllers:
                    if self.auto_color:
                        LOGGER.debug('Applying auto_color ...')
                        set_auto_color(controllers)
                    return True

    def snap_items(self):
        if not self.selected_items:
            raise RuntimeError(
                'Please select at least one item that you want to snap')

        if not self.snap_targets:
            raise RuntimeError(
                'Please load at least one snap_target before '
                'snaping'.format(
                    self.snap_targets))

        snap_items(
            items_to_snap=self.selected_items,
            target_items=self.snap_targets)

    def set_draw_style(self, index):
        """Set Selected Joints' Draw Style."""
        LOGGER.debug('index: {}'.format(index))
        joints.set_draw_style(self.selected_joints, index)

    def set_normal_display(self):
        """Set normal display."""
        display.set_items_display_type(self.selected_transforms, force=True,
                                       ignore_disabled=False, value=0)

    def set_template_display(self):
        """Set template display."""
        display.set_items_display_type(self.selected_transforms, force=True,
                                       ignore_disabled=False, value=1)

    def set_reference_display(self):
        """Set reference display."""
        display.set_items_display_type(self.selected_transforms, force=True,
                                       ignore_disabled=False, value=2)

    def show_jo(self):
        """Display Joint Orient Attributes."""
        attributes.show_items_joint_orient(self.selected_joints, True)

    def hide_jo(self):
        """Hide Joint Orient Attributes."""
        attributes.show_items_joint_orient(self.selected_joints, False)

    def show_laxis(self):
        """Display Selected Items' Local Rotation Axes."""
        axes.show_items_local_axes(self.selected_transforms)

    def hide_laxis(self):
        """Hide Selected Items' Local Rotation Axes."""
        axes.hide_items_local_axes(self.selected_transforms)

    def show_ro(self):
        """
        Set Selected Items' Rotation Order attribute to Visible in the
        ChannelBox and Non-Keyable.
        """
        attributes.set_items_rotate_order_for_anim(self.selected_transforms)
