from supa.tools.lib.py_tools.qt.templates import extendable_model
reload(extendable_model)


class Model(extendable_model.ExtendableModel):
    def __init__(self):
        self.transform_type_index = 0
        self.shape_type_index = 0
        self.shape_preset_index = 0
        self.shape_direction_index = 0

        self.features_state = 0
        self.features_combo_box_index = 0

        self.transform_type = None
        self.shape_type = None
        self.shape_preset = None
        self.shape_direction = None


