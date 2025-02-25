from qtpy.QtWidgets import QAction

from smks_core.src.maya.nodes.shapes.constants import SHAPE_TYPES
from smks_core.src.maya.nodes.shapes.enums import MayaShapeType
from supa.lib.py_tools.qt.layouts._combo_menu_layout import ComboMenuLayout


class ShapeTypeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    _data_type = MayaShapeType
    _menu_name = 'Shape'
    _tooltip = 'Choose shape type'

    def __init__(self):
        super().__init__()
        self._items = list(SHAPE_TYPES)
        self._items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    def set_controller(self, controller):
        """
        Define private self._controller attribute with given controller
        parameter
        Args:
            controller:
        """
        self._controller = controller
        self._setter = controller.set_shape_type

        self.set_value(self.controller.shape_type)

    def set_value(self, value: MayaShapeType):
        super().set_value(value)

    def _set_action(self, q_action: QAction):
        """
        First run mother class's _set_action, then sets the particular
         controller property holding the setting and then run external
         callbacks
        Args:
            q_action: q_action passed as a connected signal
        """
        super()._set_action(q_action)
        if q_action.text() == 'none':
            self.setter(None)
        else:
            self.setter(self.data_type(q_action.text()))
        self._run_external_callbacks()
