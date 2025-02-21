from smks_core.src.python.properties import ctrl_property
from supa.lib.py_tools.qt.layouts.axis_combo_menu_layout import (
    AxisComboMenuLayout)


class AutoUpAxisComboMenuLayout(AxisComboMenuLayout):
    """Auto Up Axis"""
    def __init__(self, menu_name='Auto Up Axis',
                 tooltip=('Choose Auto Up Axis that allows to align chosen up '
                          'axis with any current local axis'),
                 *args,
                 **kwargs):
        super().__init__(menu_name, tooltip, *args, **kwargs)

    auto_up_axis = ctrl_property('auto_up_axis', (0, 0, 1))

    def set_controller(self, controller):
        self._controller = controller
        self.set_axis_vec(self.auto_up_axis)

    def _set_action(self, q_action):
        """
         First run mother class's _set_action, then sets the particular
         controller property holding the setting and then run external
         callbacks
         :param q_action: q_action passed as a connected signal
         :type q_action: QAction
         """
        super()._set_action(q_action)
        self.controller.auto_up_axis = self.get_axis_vec()
        self._run_external_callbacks()
