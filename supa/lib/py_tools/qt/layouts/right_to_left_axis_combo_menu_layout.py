from supa.lib.py_tools.qt.layouts._axis_combo_menu_layout import (
    _AxisComboMenuLayout)


class RightToLeftAxisComboMenuLayout(_AxisComboMenuLayout):
    """Auto Up Axis"""
    _menu_name = 'Right -> Left Axis'
    _tooltip = ('Local Axis of the Lattice transform that points from the '
               'wanted Left Side, to the wanted Right Side.')
    def set_controller(self, controller):
        self._controller = controller
        self._setter = controller.set_right_to_left_axis

        self.set_axis_vec(controller.right_to_left_axis)
