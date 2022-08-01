"""Rigging Panel Model."""
from supa.lib.py_tools.qt import extendable_model
from smks_core.rigging import DEFAULT_TRANSFORM_TYPE, DEFAULT_CONTROLLER
from smks_core.rigging import DEFAULT_DIRECTION, DEFAULT_RIG_MODE
from smks_core.rigging import DEFAULT_AUTO_COLOR_STATE
from smks_core.naming_conventions import DEFAULT_WHEEL_BLEND_ATTR_NAME
from smks_core.rigging import DEFAULT_FFD_RIG_MODE


class Model(extendable_model.ExtendableModel):

    def __init__(self):
        super(Model, self).__init__()

        # Booleans
        self.cancel_null = False
        self.auto_color_state = DEFAULT_AUTO_COLOR_STATE
        self.add_nulls_state = True
        self.auto_skin_state = True
        self.auto_rig_state = True
        self.add_mult_state = True
        self.add_controllers_state = True
        self.parent_constraint_state = True
        self.orient_constraint_state = False
        self.point_constraint_state = False
        self.scale_constraint_state = False
        self.world_leader_state = False
        self.maintain_offset_state = 2
        self.default_parent_items_state = True
        self.default_orient_items_state = True
        self.default_show_local_axis_state = True

        # Integers
        self.mirror_plane_index = 0
        self.joints_amount = 100
        self.bend_splits = 5
        self.transform_type_index = 0
        self.shape_type_index = 0
        self.shape_preset_index = 0
        self.main_axis_index = 0
        self.rig_mode_index = 0
        self.reselect_loop_idx = 0
        self.reselect_up_idx = 0
        self.orient = 2
        self.wheel_rot_sign = 1

        # Floats
        self.default_scale = 1.0
        self.joints_radius = 1.0
        self.ref_frame = 1.0
        self.scaled_frame = 2.0
        self.wheel_radius = 1.0

        # Unicodes
        self.transform_type = str(DEFAULT_TRANSFORM_TYPE)
        self.shape_type = None
        self.shape_preset = str(DEFAULT_CONTROLLER)
        self.main_axis = tuple(DEFAULT_DIRECTION)
        self.rig_mode = str(DEFAULT_RIG_MODE)
        self.base_name = ''
        self.suffix = ''
        self.up_object = ''
        self.center_item = ''
        self.get_value = ''
        self.item_ref_position = ''
        self.wheel_translate_attr = ''
        self.wheel_rot_attr = ''
        self.wheel_blend_ctrl = ''
        self.blend_attr_name = ''
        self.blend_attr_name = DEFAULT_WHEEL_BLEND_ATTR_NAME
        self.wheel_translate_attr = ''
        self.wheel_rot_attr = ''
        self.wheel_blend_ctrl = ''
        self.root_item = ''
        self.control_object = ''

        # Lists
        self.loops_selection_seq = []
        self.ups_selection_seq = []
        self.snap_targets = []
        self.leader_objects = []
        self.items_sequence = []
        self.constrained_objects = []
        self.leader_objects = []









