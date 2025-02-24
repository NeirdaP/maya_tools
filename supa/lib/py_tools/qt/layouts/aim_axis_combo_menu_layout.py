from supa.lib.py_tools.qt.layouts.axis_combo_menu_layout import (
    AxisComboMenuLayout)


class AimAxisComboMenuLayout(AxisComboMenuLayout):
    """Aim Axis"""
    _menu_name = 'Aim'
    _tooltip = 'Choose aim axis'

    def set_controller(self, controller):
        """
        Define private self._controller attribute with given controller
        parameter
        Args:
            controller:

        Returns:

        """
        self._controller = controller
        self._setter = controller.set_aim_axis

        self.set_axis_vec(controller.aim_axis)
