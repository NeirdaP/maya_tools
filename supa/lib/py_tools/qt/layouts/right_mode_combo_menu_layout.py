from smks_core.src.maya.rigging.constants import RIG_MODES
from smks_core.src.python.properties import ctrl_property
from supa.lib.py_tools.qt.layouts.combo_menu_layout import ComboMenuLayout


class RigModeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    def __init__(self, *args, **kwargs):
        super().__init__(menu_name='Mode', tooltip='Choose rig mode', *args,
                         **kwargs)
        self._items = list(RIG_MODES)
        # self.items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    rig_mode = ctrl_property('rig_mode', 'hierarchy')

    def set_controller(self, controller):
        self._controller = controller
        self.set_value(self.rig_mode)

    def _set_action(self, q_action):
        """
         First run mother class's _set_action, then sets the particular
         controller property holding the setting and then run external
         callbacks
         :param q_action: q_action passed as a connected signal
         :type q_action: QAction
         """
        super()._set_action(q_action)
        self.rig_mode = q_action.text()
        self._run_external_callbacks()
