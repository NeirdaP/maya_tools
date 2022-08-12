from smks_core.utils.python.properties import model_property
from smks_core.logging import LOGGER
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME
from six import string_types
# from smks_core.utils.maya.selection import get_selected_shape
from supa.lib.py_tools.pattern_templates.abstract_mvc_package.maya_controller\
    import MayaMVCController


class ModelController(MayaMVCController):

    def __init__(self, model, view):
        super(ModelController, self).__init__(model, view)
        self._model = model

    @property
    def model(self):
        return self._model

    center_selection_seq = model_property('center_selection_seq', [])
    ups_selection_seq = model_property('ups_selection_seq', [])
    base_name = model_property('base_name', '')
    transform_type = model_property('_transform_type', 'joint')
    shape_type = model_property('shape_type', None)
    shape_preset = model_property('shape_preset', 'Circle')
    auto_parent = model_property('auto_parent', True)
    auto_orient = model_property('auto_orient', True)
    naming_convention_name = model_property(
        'naming_convention_name', DEFAULT_NAMING_CONVENTION_NAME)
    mirror_plane = model_property('mirror_plane', None)
    mirror_plane_index = model_property('mirror_plane_index', 0)
    auto_rig = model_property('auto_rig', True)
    add_nulls = model_property('add_nulls', True)
    shape_direction = model_property('shape_direction', '')
    rig_mode = model_property('rig_mode', 'hierarchy')
    auto_color = model_property('auto_color', True)
    aim_axis = model_property('aim_axis', (0, 1, 0))
    up_axis = model_property('up_axis', (0, 0, 1))
    snap_targets = model_property('snap_targets', [])
    cancel_null = model_property('cancel_null', False)
    item_ref_position = model_property('item_ref_position', None)
    scale = model_property('scale', 1.0)
    auto_scale = model_property('auto_scale', True)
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
    auto_up_axis = model_property('auto_up_axis', (0, 0, 1))
    auto_skin = model_property('auto_skin', True)
    right_to_left_axis = model_property('right_to_left_axis', (1, 0, 0))

    # @property
    # def selected_shape(self):
    #     return get_selected_shape()

    @property
    def scale_vec(self):
        return (self.scale, ) * 3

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
