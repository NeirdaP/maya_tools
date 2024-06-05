from qtpy.QtWidgets import QVBoxLayout

from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDialog
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class View(MayaDialog):
    ui_name = 'Supa_World_Space_Tool'

    def __init__(self):
        super().__init__()
        self._controller = None

        self.setLayout(QVBoxLayout())
        self.add_button = SmartButton(icon=SmartIcon('add'))
        self.remove_button = SmartButton(icon=SmartIcon('remove'))

        self.layout().addWidget(self.add_button)
        self.layout().addWidget(self.remove_button)

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller
        self.add_button.subscribe(controller.add_world_constraint_on_selected)
        self.remove_button.subscribe(
            controller.remove_world_constraint_on_selected)
