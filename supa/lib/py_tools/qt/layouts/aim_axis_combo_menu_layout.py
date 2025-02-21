from qtpy.QtWidgets import QAction

from smks_core.src.python.properties import ctrl_property
from supa.lib.py_tools.qt.layouts.axis_combo_menu_layout import (
    AxisComboMenuLayout)


class AimAxisComboMenuLayout(AxisComboMenuLayout):
    """Aim Axis"""
    def __init__(self, menu_name='Aim Axis', tooltip='Choose axis', *args,
                 **kwargs):
        super().__init__(menu_name, tooltip, *args, **kwargs)

    aim_axis = ctrl_property('aim_axis', (0, 1, 0))

    def set_controller(self, controller):
        """
        Define private self._controller attribute with given controller
        parameter
        Args:
            controller:

        Returns:

        """
        self._controller = controller
        self.set_axis_vec(self.aim_axis)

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
        self.aim_axis = self.get_axis_vec()
        self._run_external_callbacks()
