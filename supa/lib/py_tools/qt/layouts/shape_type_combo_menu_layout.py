from smks_core.src.maya.nodes.shapes.constants import SHAPE_TYPES
from smks_core.src.python.properties import ctrl_property
from supa.lib.py_tools.qt.layouts.combo_menu_layout import ComboMenuLayout


class ShapeTypeComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    def __init__(self, *args, **kwargs):
        super().__init__(menu_name='Shape', tooltip='Choose shape type',
                         *args, **kwargs)
        self._items = list(SHAPE_TYPES)
        self._items.insert(0, 'none')
        self.set_items()
        self.initialize(0)

    shape_type = ctrl_property('shape_type', None)

    def set_controller(self, controller):
        """
        Define private self._controller attribute with given controller
        parameter
        :param controller: controller
        :type controller: Controller
        """
        self._controller = controller
        self.set_value(self.shape_type)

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
            self.shape_type = None
        else:
            self.shape_type = q_action.text()
        self._run_external_callbacks()
