"""Rigging Panel Model."""
from supa.tools.lib.py_tools.qt import extendable_model
from supa.tools.lib.py_tools.rigging import lib
# reload(extendable_model)
# reload(lib)


class Model(extendable_model.ExtendableModel):
    def __init__(self):
        self.transform_type_index = 0
        self.shape_type_index = 0
        self.shape_preset_index = 0
        self.shape_direction_index = 0
        self.rig_mode_index = 0

        self.transform_type = str(lib.DEFAULT_TRANSFORM_TYPE)
        self.shape_type = None
        self.shape_preset = str(lib.DEFAULT_CONTROLLER)
        self.shape_direction = tuple(lib.DEFAULT_DIRECTION)
        self.rig_mode = str(lib.DEFAULT_RIG_MODE)
