"""Rigging Panel Model."""
from supa.lib.py_tools.qt import extendable_model
from smks_core.rigging import DEFAULT_TRANSFORM_TYPE, DEFAULT_CONTROLLER
from smks_core.rigging import DEFAULT_DIRECTION, DEFAULT_RIG_MODE


class Model(extendable_model.ExtendableModel):

    def __init__(self):
        super(Model, self).__init__()
        self.transform_type_index = 0
        self.shape_type_index = 0
        self.shape_preset_index = 0
        self.shape_direction_index = 0
        self.rig_mode_index = 0

        self.transform_type = str(DEFAULT_TRANSFORM_TYPE)
        self.shape_type = None
        self.shape_preset = str(DEFAULT_CONTROLLER)
        self.shape_direction = tuple(DEFAULT_DIRECTION)
        self.rig_mode = str(DEFAULT_RIG_MODE)
        self.default_scale = 1.0
