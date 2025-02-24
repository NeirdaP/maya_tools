from supa.lib.py_tools.qt.layouts._axis_combo_menu_layout import (
    _AxisComboMenuLayout)


class AimAxisComboMenuLayout(_AxisComboMenuLayout):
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
