
from smks_core.src.logging import LOGGER
from qtpy.QtWidgets import QVBoxLayout, QGridLayout

from smks_core.src.maya.nodes.shapes.enums import MayaShapeType
from supa.lib.py_tools.qt.layouts.aim_axis_combo_menu_layout import (
    AimAxisComboMenuLayout)
from supa.lib.py_tools.qt.layouts.naming_convention_combo_menu_layout import (
    NamingConventionComboMenuLayout)
from supa.lib.py_tools.qt.layouts.rig_mode_combo_menu_layout import (
    RigModeComboMenuLayout)
from supa.lib.py_tools.qt.layouts.shape_preset_combo_menu_layout import (
    ShapePresetComboMenuLayout)
from supa.lib.py_tools.qt.layouts.shape_type_combo_menu_layout import (
    ShapeTypeComboMenuLayout)
from supa.lib.py_tools.qt.layouts.transform_type_combo_menu_layout import (
    TransformTypeComboMenuLayout)
from supa.lib.py_tools.qt.layouts.up_axis_combo_menu_layout import (
    UpAxisComboMenuLayout)


class MenusLayout(QVBoxLayout):
    def __init__(self):
        super().__init__()
        self._controller = None
        self.setContentsMargins(0, 0, 0, 0)
        self.transform_type_layout = TransformTypeComboMenuLayout()
        self.shape_type_layout = ShapeTypeComboMenuLayout()
        self.shape_preset_layout = ShapePresetComboMenuLayout()
        self.aim_axis_layout = AimAxisComboMenuLayout()
        self.up_axis_layout = UpAxisComboMenuLayout()

        self.rig_mode_layout = RigModeComboMenuLayout()
        self.naming_convention_layout = NamingConventionComboMenuLayout()

        menu_layout = QGridLayout()
        menu_layout.addLayout(self.transform_type_layout, 0, 0)
        menu_layout.addLayout(self.shape_type_layout, 0, 1)
        menu_layout.addLayout(self.shape_preset_layout, 0, 2)
        menu_layout.addLayout(self.aim_axis_layout, 0, 3)
        menu_layout.addLayout(self.up_axis_layout, 0, 4)
        menu_layout.addLayout(self.rig_mode_layout, 0, 5)
        menu_layout.addLayout(self.naming_convention_layout, 0, 6)

        self.addLayout(menu_layout)
        # self.addStretch()

    @property
    def controller(self):
        return self._controller

    @property
    def shape_type(self):
        return self.controller.shape_type

    def set_controller(self, controller):
        LOGGER.info(f'Setting controller: {controller} on {self}')
        self._controller = controller

        self.transform_type_layout.set_controller(self.controller)
        self.shape_type_layout.set_controller(self.controller)
        self.shape_preset_layout.set_controller(self.controller)
        self.aim_axis_layout.set_controller(self.controller)
        self.up_axis_layout.set_controller(self.controller)
        self.rig_mode_layout.set_controller(self.controller)
        self.naming_convention_layout.set_controller(self.controller)

        # Make preset_layout subscribe to shape_type_layout to update when
        # the later is triggered
        self.shape_type_layout.subscribe(self._update_preset_layout)
        self._update_preset_layout()

    def set_naming_convention_index(self, naming_convention_index):
        self.controller.naming_convention_index = naming_convention_index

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
        LOGGER.info(f'Updating self.shape_type: {self.shape_type}')
        state = self.shape_type is MayaShapeType.NURBS_CURVE
        LOGGER.info(f'state: {state}')
        self.shape_preset_layout.set_widgets_enabled(state)
