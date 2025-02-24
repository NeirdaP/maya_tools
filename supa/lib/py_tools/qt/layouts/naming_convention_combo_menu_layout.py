from qtpy.QtWidgets import QAction

from smks_core.src.logging import LOGGER
from smks_core.src.maya.naming_conventions.enums import NamingConventionName
from smks_core.src.maya.naming_conventions.utils import get_convention_names
from supa.lib.py_tools.qt.layouts._combo_menu_layout import ComboMenuLayout
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class NamingConventionComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    _data_type = NamingConventionName
    _menu_name = 'Naming'
    _tooltip = 'Choose naming convention'

    @staticmethod
    def get_icon(_type):
        if _type.lower() == 'supamonks':
            return SmartIcon(_type, color='yellow')
        return SmartIcon(_type)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._items = get_convention_names()
        self.set_items()
        self.initialize(0)

    @property
    def ui_naming_convention_name(self):
        return self.controller.ui_naming_convention_name

    def set_controller(self, controller):
        self._controller = controller
        self.set_value(controller.ui_naming_convention_name)

    def set_value(self, value: NamingConventionName):
        for i, action in enumerate(self.menu.actions()):
            # cast into Enum instance
            valid_value = self.data_type(action.text())
            if value is valid_value:
                self._set_action(action)
                return
        raise ValueError('Unable to find any action with a text matching '
                         f'value: {value}')

    def _set_action(self, q_action: QAction):
        """
        First run mother class's _set_action, then sets the particular
        controller property holding the setting and then run external callbacks
        Args:
            q_action: q_action passed as a connected signal
        """
        super()._set_action(q_action)
        self.controller.set_ui_naming_convention_name(
                self._data_type(q_action.text()))
        self._run_external_callbacks()
