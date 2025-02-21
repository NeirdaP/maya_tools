from smks_core.src.maya.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.src.python.properties import ctrl_property
from supa.lib.py_tools.qt.layouts.combo_menu_layout import ComboMenuLayout


class TransformTypeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    def __init__(self, *args, **kwargs):
        super().__init__(menu_name='Transform',
                         tooltip='Choose transform type',
                         *args, **kwargs)
        self._items = list(TRANSFORM_TYPES)
        self._items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    transform_type = ctrl_property('transform_type', None)

    def set_controller(self, controller):
        """
        Define private self._controller attribute with given controller
        parameter
        :param controller: controller
        :type controller: Controller
        """
        self._controller = controller
        self.set_value(self.transform_type)
        self.menu.triggered.connect(self._set_action)

    def _set_action(self, q_action):
        """
         First run mother class's _set_action, then sets the particular
         controller property holding the setting and then run external
         callbacks
         :param q_action: q_action passed as a connected signal
         :type q_action: QAction
         """
        super()._set_action(q_action)
        if q_action.text() == 'none':
            self.transform_type = None
        else:
            self.transform_type = q_action.text()
        self._run_external_callbacks()
