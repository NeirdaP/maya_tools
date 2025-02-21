from smks_core.src.logging import LOGGER
from smks_core.src.python.maths.constants import ALL_AXES, ALL_AXES_VEC
from supa.lib.py_tools.qt.layouts.combo_menu_layout import ComboMenuLayout
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class AxisComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    @staticmethod
    def get_icon(_type):
        return SmartIcon(_type.replace('-', 'minus_'))

    def __init__(self, menu_name='Axis', tooltip='Choose axis', *args,
                 **kwargs):
        super().__init__(menu_name, tooltip, *args, **kwargs)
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

    def set_axis_vec(self, value):
        for i, action in enumerate(self.menu.actions()):
            LOGGER.info('action.text(): {}'.format(action.text()))
            if tuple(value) == tuple(self.axes_vec[i]):
                LOGGER.info(
                    'Setting action number {} from matching value {}'.format(
                        i, value))
                self._set_action(action)
                return
            elif value is None and action.text() == 'none':
                LOGGER.info(f'Setting action number {i} from matching value '
                            f'{value}')
                self._set_action(action)
                return
        raise ValueError('Unable to find any action with a text matching value'
                         ': {value}')

    def get(self):
        return self.get_axis_vec()
