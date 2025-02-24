from supa.lib.py_tools.qt.layouts._axis_combo_menu_layout import (
    _AxisComboMenuLayout)


class UpAxisComboMenuLayout(_AxisComboMenuLayout):
    """Up Axis"""
    _menu_name = 'Up'
    _tooltip = 'Choose up axis'

    def set_controller(self, controller):
        self._controller = controller
        self._setter = controller.set_up_axis

        self.set_axis_vec(controller.up_axis)
