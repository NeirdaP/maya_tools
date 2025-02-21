from smks_core.src.maya.naming_conventions.tools import get_convention_names
from smks_core.src.maya.naming_conventions.constants import \
    DEFAULT_NAMING_CONVENTION_NAME
from smks_core.src.python.properties import ctrl_property
from supa.lib.py_tools.qt.layouts.combo_menu_layout import ComboMenuLayout
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class NamingConventionComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    @staticmethod
    def get_icon(_type):
        if _type.lower() == 'supamonks':
            return SmartIcon(_type, color='yellow')
        return SmartIcon(_type)

    def __init__(self, *args, **kwargs):
        super().__init__(menu_name='Naming',
                         tooltip='Choose naming convention',
                         *args, **kwargs)
        self._items = get_convention_names()
        self.set_items()
        self.initialize(0)

    ui_naming_convention_name = ctrl_property('ui_naming_convention_name',
                                              DEFAULT_NAMING_CONVENTION_NAME)

    def set_controller(self, controller):
        self._controller = controller
        self.set_value(self.ui_naming_convention_name)

    def _set_action(self, q_action):
        """
        First run mother class's _set_action, then sets the particular
        controller property holding the setting and then run external callbacks
        :param q_action: q_action passed as a connected signal
        :type q_action: QAction
        """
        super()._set_action(q_action)
        self.ui_naming_convention_name = q_action.text()
        self._run_external_callbacks()
