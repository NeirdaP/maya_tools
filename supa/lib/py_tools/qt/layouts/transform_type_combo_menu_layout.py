from typing import Optional

from qtpy.QtWidgets import QAction

from smks_core.src.maya.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.python.properties import ctrl_property
from supa.lib.py_tools.qt.layouts._combo_menu_layout import ComboMenuLayout


class TransformTypeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    _data_type = MayaXform
    _menu_name = 'Transform'
    _tooltip = 'Choose transform type'

    def __init__(self):
        super().__init__()
        self._items = list(TRANSFORM_TYPES)
        self._items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    transform_type = ctrl_property('transform_type', None)

    def set_controller(self, controller):
        """
        Define private self._controller attribute with given controller
        parameter
        Args:
            controller:
        """
        self._controller = controller
        self.set_value(self.transform_type)
        self.menu.triggered.connect(self._set_action)
        
    def set_value(self, value: Optional[MayaXform]):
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
            self.controller.set_transform_type(None)
        else:
            self.controller.set_transform_type(self.data_type(q_action.text()))
        self._run_external_callbacks()
