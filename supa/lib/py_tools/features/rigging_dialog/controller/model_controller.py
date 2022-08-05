from smks_core.utils.python.properties import model_property
from smks_core import naming_conventions
from smks_core.logging import LOGGER
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from six import string_types
from smks_core.utils.maya.exceptions import SelectionError
from smks_core.utils.maya.selection import get_selected_transforms
from smks_core.utils.maya.selection import get_selected_joints
from smks_core.utils.maya.selection import get_selected_items
from smks_core.utils.maya.selection import get_selected_curves


class ModelController(object):

    def __init__(self, model):
        super(ModelController, self).__init__()
        self._model = model

    @property
    def model(self):
        return self._model

    center_selection_seq = model_property('center_selection_seq', [])
    ups_selection_seq = model_property('ups_selection_seq', [])
    transform_type = model_property('transform_type', 'joint')
    base_name = model_property('base_name', '')
    shape_type = model_property('shape_type', None)
    shape_preset = model_property('shape_preset', 'Circle')
    auto_parent = model_property('auto_parent', True)
    auto_orient = model_property('auto_orient', True)
    naming_convention_name = model_property(
        'naming_convention_name', 'Supamonks')
    mirror_plane = model_property('mirror_plane', None)
    mirror_plane_index = model_property('mirror_plane_index', 0)
    auto_rig = model_property('auto_rig', '')
    add_nulls = model_property('add_nulls', '')
    shape_direction = model_property('shape_direction', '')
    rig_mode = model_property('rig_mode', 'hierarchy')
    auto_color = model_property('auto_color', '')
    aim_axis = model_property('aim_axis', (0, 1, 0))
    up_axis = model_property('up_axis', (0, 0, 1))
    snap_targets = model_property('snap_targets', [])
    cancel_null = model_property('cancel_null', False)
    item_ref_position = model_property('item_ref_position', None)
    scale = model_property('scale', 1.0)
    # transform_type_index = model_property('transform_type_index', 0)
    # shape_type_index = model_property('shape_type_index', 0)
    # shape_preset_index = model_property('shape_preset_index', 0)
    # aim_axis_index = model_property('aim_axis_index', 1)
    # up_axis_index = model_property('up_axis_index', 2)
    # rig_mode_index = model_property('rig_mode_index', 0)
    show_local_axes = model_property('show_local_axes', True)
    check_twist = model_property('check_twist', True)
    delete_tmp_curves = model_property('delete_tmp_curves', True)
    rivet_suffix = model_property('rivet_suffix', 'rivet')
    replace_shape = model_property('replace_shape', True)

    @property
    def selected_items(self):
        selected_items = get_selected_items()
        if not selected_items:
            raise SelectionError('Please selected at least one item node.')
        return selected_items

    @property
    def ordered_selected_items(self):
        selected_items = get_selected_items(os=True, fl=True)
        if not selected_items:
            raise SelectionError('Please selected at least one item node.')
        return selected_items

    @property
    def selected_transforms(self):
        selected_transforms = get_selected_transforms()
        if not selected_transforms:
            raise SelectionError('Please selected at least one transform node.')
        return selected_transforms

    @property
    def naming_convention(self):
        """
        Return a naming convention instance based on the current value set in
        self.naming_convention_name
        :return: naming convention instance
        :rtype: NamingConvention
        """
        return naming_conventions.get_convention(self.naming_convention_name)

    @property
    def naming_convention_index(self):
        """
        Return a naming convention index based on the current value set in
        self.naming_convention_name
        :return: index
        :rtype: int
        """
        return naming_conventions.get_convention_index(self.naming_convention)

    @property
    def selected_joints(self):
        selected_joints = get_selected_joints()
        if not selected_joints:
            raise SelectionError('Please selected at least one joint node.')
        return selected_joints

    @property
    def selected_curves(self):
        return get_selected_curves()

    @property
    def selected_shape(self):
        return selected_shape()

    @property
    def scale_vec(self):
        return (self.scale, ) * 3

    def set_center_selection_seq(self, value):
        self.center_selection_seq = value

    def set_ups_selection_seq(self, value):
        self.ups_selection_seq = value

    def set_transform_type(self, value):
        self.transform_type = value

    def set_base_name(self, value):
        self.base_name = value

    def set_shape_type(self, value):
        self.shape_type = value

    def set_shape_preset(self, value):
        self.shape_preset = value

    def set_auto_parent(self, value):
        self.auto_parent = value

    def set_auto_orient(self, value):
        self.auto_orient = value

    def set_mirror_plane(self, value):
        self.mirror_plane = value

    def set_mirror_plane_index(self, value):
        self.mirror_plane_index = value

    def set_auto_rig(self, value):
        self.auto_rig = value

    def set_add_nulls(self, value):
        self.add_nulls = value

    def set_shape_direction(self, value):
        self.shape_direction = value

    def set_rig_mode(self, value):
        self.rig_mode = value

    def set_auto_color(self, value):
        self.auto_color = value

    def set_aim_axis(self, value):
        self.aim_axis = value

    def set_up_axis(self, value):
        self.up_axis = value

    def set_snap_targets(self, value):
        self.snap_targets = value

    def set_cancel_null(self, value):
        self.cancel_null = value

    def set_item_ref_position(self, value):
        self.item_ref_position = value

    def set_scale(self, value):
        self.scale = value

    def set_naming_convention_name(self, naming_convention_name):
        if not isinstance(naming_convention_name, string_types):
            raise TypeError('Expected a naming_convention_name, '
                            'got {}'.format(type(naming_convention_name)))
        self.naming_convention_name = naming_convention_name

    def set_show_local_axes(self, value):
        self.show_local_axes = value

    def set_reverse_axis_combo_box(self, axis):
        if axis == 'X':
            self.shape_scale = (-1, 1, 1)
        elif axis == 'Y':
            self.shape_scale = (1, -1, 1)
        elif axis == 'Z':
            self.shape_scale = (1, 1, -1)
        else:
            self.shape_scale = (1, 1, 1)

    def set_replace_shape(self, state):
        self.replace_shape = state
        LOGGER.debug("self.replace_shape: {}".format(self.replace_shape))
