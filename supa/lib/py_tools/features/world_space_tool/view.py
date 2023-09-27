from qtpy.QtWidgets import QVBoxLayout

from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt.smart_widgets import SmartButton, SmartIcon


class View(MayaDockableDialog):
    ui_name = 'Supa_World_Space_Tool'

    def __init__(self):
        super().__init__(parent=self.maya_window)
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
        self.add_button.subscribe(self.controller.add_world_constraint_on_selected)
        self.remove_button.subscribe(self.controller.remove_world_constraint_on_selected)
