from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout

from smks_core.src.qt.widgets.maya_widget import MayaWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class View(MayaWidget):
    ui_name = 'Supa_World_Space_Tool'

    add_world_constraint_on_selected_clicked = Signal()
    remove_world_constraint_on_selected_clicked = Signal()

    def __init__(self):
        super().__init__()

        self.setLayout(QVBoxLayout())
        add_button = SmartButton(icon=SmartIcon('add'))
        add_button.clicked.connect(
                self.add_world_constraint_on_selected_clicked)
        remove_button = SmartButton(icon=SmartIcon('remove'))
        remove_button.clicked.connect(
                self.remove_world_constraint_on_selected_clicked)

        self.layout().addWidget(add_button)
        self.layout().addWidget(remove_button)
