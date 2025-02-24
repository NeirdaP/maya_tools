from PySide2.QtWidgets import QAction

from smks_core.src.maya.nodes.shapes.presets.controller import (
    ShapePresetController)
from smks_core.src.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.src.maya.rigging.constants import DEFAULT_CONTROLLER
from smks_core.src.python.properties import ctrl_property
from supa.lib.py_tools.qt.layouts._combo_menu_layout import ComboMenuLayout


class ShapePresetComboMenuLayout(ComboMenuLayout):
    """Shape Preset"""
    _data_type = ShapePreset
    _menu_name = 'Preset'
    _tooltip = 'Choose shape preset'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.shape_preset_controller = ShapePresetController()
        self._items = self.shape_preset_controller.get_ordered_shapes_list(
                DEFAULT_CONTROLLER)
        # self.items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    shape_preset = ctrl_property('shape_preset', 'Circle')
    # shape_preset_index = ctrl_property('transform_type_index', None)

    def set_controller(self, controller):
        """
        Define private self._controller attribute with given controller
        parameter
        Args:
            controller:
        """
        self._controller = controller
        self._setter = controller.set_shape_preset

        self.set_value(self.shape_preset)

    def _set_action(self, q_action: QAction):
        """
        First run mother class's _set_action, then sets the particular
         controller property holding the setting and then run external
         callbacks
        Args:
            q_action: q_action passed as a connected signal

        Returns:

        """
        super()._set_action(q_action)
        if q_action.text() == 'none':
            self.setter(None)
        else:
            self.setter(self.data_type(q_action.text()))
        self._run_external_callbacks()
