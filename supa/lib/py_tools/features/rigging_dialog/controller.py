from smks_core.utils.python.properties import model_property
from smks_core.logging import LOGGER, SPACE
from smks_core.utils.maya import naming
from smks_core.utils.maya import selection
from smks_core.rigging import create_placed_item
from smks_core.rigging.display import set_auto_color
from smks_core.rigging.rig_tools import rig_items
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.utils.maya.exceptions import SelectionError


class RiggingDialogController(object):

    center_selection_seq = model_property('center_selection_seq', [])
    ups_selection_seq = model_property('ups_selection_seq', [])
    transform_type = model_property('transform_type', 'joint')
    base_name = model_property('base_name', '')
    shape_type = model_property('shape_type', None)
    shape_preset = model_property('shape_preset', '')
    auto_parent = model_property('auto_parent', True)
    auto_orient = model_property('auto_orient', True)
    naming_convention = model_property('naming_convention',
                                       DEFAULT_NAMING_CONVENTION)
    mirror_plane = model_property('mirror_plane', None)
    mirror_plane_index = model_property('mirror_plane_index', 0)
    auto_rig = model_property('auto_rig', '')
    add_nulls = model_property('add_nulls', '')
    shape_direction = model_property('shape_direction', '')
    rig_mode = model_property('rig_mode', '')
    auto_color = model_property('auto_color', '')
    aim_axis = model_property('aim_axis', (0, 1, 0))
    up_axis = model_property('up_axis', (0, 0, 1))

    def __init__(self, model, view):
        super(RiggingDialogController, self).__init__()
        self._model = model
        self._view = view

        self.view.set_controller(self)
        self.view.show()

    @property
    def model(self):
        return self._model

    @property
    def view(self):
        return self._view

    @property
    def selected_items(self):
        selected_items = selection.get_selected_items()
        if not selected_items:
            raise SelectionError('Please selected at least one item node.')
        return selected_items

    @staticmethod
    def get_selected_transforms():
        selected_transforms = selection.get_selected_transforms()
        return selected_transforms

    default_scale = model_property('default_scale', 1.0)

    transform_type_index = model_property('transform_type_index', 0)
    shape_type_index = model_property('shape_type_index', 0)
    shape_preset_index = model_property('shape_preset_index', 0)
    aim_axis_index = model_property('aim_axis_index', 1)
    up_axis_index = model_property('up_axis_index', 2)
    rig_mode_index = model_property('rig_mode_index', 0)
    naming_convention_index = model_property('naming_convention_index', 0)
    show_local_axes = model_property('show_local_axes', True)

    def print_model(self):
        LOGGER.info('self.model: {}'.format(self.model))
        for key, value in self.model.__dict__.iteritems():
            LOGGER.info('{}- {}: {}'.format(SPACE, key, value))

    def get_pre_filled_base_name(self):
        """Get pre filled base name."""
        # Get base_name from first selected item
        base_name = 'new_{}'.format(self.transform_type)
        selected_transforms = self.get_selected_transforms()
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
        LOGGER.debug('self.transform_type: {}'.format(self.transform_type))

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
