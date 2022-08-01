from smks_core.logging import LOGGER
from qtpy import QtWidgets
from supa.lib.py_tools.qt.layouts import combo_menu_layouts as cml
from supa.lib.py_tools.qt.layouts import shape_scale_layout
from smks_core.utils.python.properties import ctrl_property


class MenusLayout(QtWidgets.QVBoxLayout):
    def __init__(self, *args, **kwargs):
        super(MenusLayout, self).__init__(*args, **kwargs)
        self._controller = None
        self.setContentsMargins(0, 0, 0, 0)
        self.transform_type_layout = cml.TransformTypeComboMenuLayout()
        self.shape_type_layout = cml.ShapeTypeComboMenuLayout()
        self.shape_preset_layout = cml.ShapePresetComboMenuLayout()
        self.aim_axis_layout = cml.AxisComboMenuLayout(menu_name='Aim',
                                                        tooltip='Choose aim '
                                                                'axis')
        self.up_axis_layout = cml.AxisComboMenuLayout(menu_name='Up',
                                                      tooltip='Choose up axis')

        # Make preset_layout subscribe to shape_type_layout to update when
        # the later is triggered
        self.shape_type_layout.subscribe(self._update_preset_layout)

        self.shape_scale_layout = shape_scale_layout.ShapeScaleLayout()
        self.rig_mode_layout = cml.RigModeComboMenuLayout()
        self.naming_convention_layout = cml.NamingConventionComboMenuLayout()

        menu_layout = QtWidgets.QGridLayout()
        menu_layout.addLayout(self.transform_type_layout, 0, 0)
        menu_layout.addLayout(self.shape_type_layout, 0, 1)
        menu_layout.addLayout(self.shape_preset_layout, 0, 2)
        menu_layout.addLayout(self.aim_axis_layout, 0, 3)
        menu_layout.addLayout(self.up_axis_layout, 0, 4)
        menu_layout.addLayout(self.rig_mode_layout, 0, 5)
        menu_layout.addLayout(self.naming_convention_layout, 0, 6)

        self.addLayout(menu_layout)
        self.addLayout(self.shape_scale_layout)
        # self.addStretch()

    # transform_type = ctrl_property('transform_type')
    # shape_type = ctrl_property('shape_type')
    # shape_preset = ctrl_property('shape_preset')
    # aim_axis = ctrl_property('aim_axis')
    # up_axis = ctrl_property('up_axis')
    # rig_mode = ctrl_property('rig_mode')
    # naming_convention = ctrl_property('naming_convention')
    scale = ctrl_property('scale')

    @property
    def transform_type(self):
        return self.transform_type_layout.get()

    @property
    def shape_type(self):
        return self.shape_type_layout.get()

    @property
    def shape_preset(self):
        return self.shape_preset_layout.get()

    @property
    def aim_axis(self):
        return self.aim_axis_layout.get()

    @property
    def up_axis(self):
        return self.up_axis_layout.get()

    @property
    def rig_mode(self):
        return self.rig_mode_layout.get()

    @property
    def naming_convention(self):
        return self.naming_convention_layout.get()

    transform_type_index = ctrl_property('transform_type_index', 0)
    shape_type_index = ctrl_property('shape_type_index', 0)
    shape_preset_index = ctrl_property('shape_preset_index', 0)
    aim_axis_index = ctrl_property('aim_axis_index', 0)
    up_axis_index = ctrl_property('up_axis_index', 0)
    rig_mode_index = ctrl_property('rig_mode_index', 0)
    naming_convention_index = ctrl_property('naming_convention_index', 0)

    def set_controller(self, controller):
        LOGGER.info('Setting controller: {} on {}'.format(controller, self))
        self._controller = controller

        self.shape_scale_layout.set_controller(self.controller)
        self.transform_type_layout.initialize(self.transform_type_index)
        self.shape_type_layout.initialize(self.shape_type_index)
        self.shape_preset_layout.initialize(self.shape_preset_index)
        self.aim_axis_layout.initialize(self.aim_axis_index)
        self.up_axis_layout.initialize(self.up_axis_index)
        self.rig_mode_layout.initialize(self.rig_mode_index)
        self.naming_convention_layout.initialize(self.naming_convention_index)

    @property
    def controller(self):
        return self._controller

    def subscribe(self, callback):
        for layout in (self.transform_type_layout, self.shape_type_layout):
            layout.subscribe(callback)

    def initialize_shape_type(self, *args, **kwargs):
        self.shape_type_layout.initialize(*args, **kwargs)

    def initialize_aim_axis(self, *args, **kwargs):
        self.aim_axis_layout.initialize(*args, **kwargs)

    def initialize_up_axis(self, *args, **kwargs):
        self.up_axis_layout.initialize(*args, **kwargs)

    def _update_preset_layout(self):
        LOGGER.info('Updating self.shape_preset_layout')
        LOGGER.info('Updating self.shape_type: {}'.format(self.shape_type))
        state = self.shape_type =='nurbsCurve'
        LOGGER.info('state: {}'.format(state))
        self.shape_preset_layout.set_widgets_enabled(state)