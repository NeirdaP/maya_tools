from qtpy.QtWidgets import QAction

from smks_core.src.logging import LOGGER
from smks_core.src.python.maths.constants import ALL_AXES, ALL_AXES_VEC
from smks_core.src.python.maths.data_formats import Vector3D
from supa.lib.py_tools.qt.layouts._combo_menu_layout import ComboMenuLayout
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class _AxisComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    _data_type = Vector3D
    _menu_name = 'Axis'
    _tooltip = 'Choose axis'

    @staticmethod
    def get_icon(_type):
        return SmartIcon(_type.replace('-', 'minus_'))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._items = tuple(ALL_AXES)
        self._axes_vec = tuple(ALL_AXES_VEC)
        # self.items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    @property
    def axes_vec(self):
        return self._axes_vec

    def get_axis(self):
        value = self.label.text()
        if value == 'none':
            return None
        else:
            return value

    def get_axis_vec(self):
        # index = self.items.index(self.get_axis())
        return self.axes_vec[self.index]

    def get_typed_data(self, avis_vec) -> Vector3D:
        return self.data_type(*avis_vec)

    def _set_action(self, q_action: QAction):
        """
        First run mother class's _set_action, then sets the particular
        controller property holding the setting and then run external callbacks
        Args:
            q_action: q_action passed as a connected signal
        """
        super()._set_action(q_action)
        self.setter(self.get_typed_data(self.get_axis_vec()))
        self._run_external_callbacks()

    def set_axis_vec(self, value):
        for i, action in enumerate(self.menu.actions()):
            if tuple(value) == tuple(self.axes_vec[i]):
                self._set_action(action)
                return
            elif value is None and action.text() == 'none':
                self._set_action(action)
                return
        raise ValueError('Unable to find any action with a text matching value'
                         f': {value}')

    def get(self):
        return self.get_axis_vec()
