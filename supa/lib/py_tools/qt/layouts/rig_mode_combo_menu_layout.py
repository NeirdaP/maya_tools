from qtpy.QtWidgets import QAction

from smks_core.src.maya.rigging.enums import RigModeName
from supa.lib.py_tools.qt.layouts._combo_menu_layout import ComboMenuLayout


class RigModeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    _data_type = RigModeName
    _menu_name = 'Mode'
    _tooltip = 'Choose rig mode'
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._items = [_.value for _ in RigModeName]
        # self.items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    def set_controller(self, controller):
        self._controller = controller
        self.set_value(controller.rig_mode)
        self._setter = controller.set_rig_mode
        
    def set_value(self, value: RigModeName):
        super().set_value(value)

    def _set_action(self, q_action: QAction):
        """
        First run mother class's _set_action, then sets the particular
        controller property holding the setting and then run external callbacks
        Args:
            q_action: q_action passed as a connected signal
        """
        super()._set_action(q_action)
        self.rig_mode = q_action.text()
        self._run_external_callbacks()
