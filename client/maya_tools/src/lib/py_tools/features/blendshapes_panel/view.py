from qtpy.QtWidgets import QVBoxLayout
from qtpy.QtCore import Signal

from smks_core.src.qt.widgets.buttons.round_buttons import RoundButton
from smks_core.src.qt.widgets.maya_widget import MayaWidget


class BlendshapesPanelMayaWidget(MayaWidget):
    symmetry_axis_changed = Signal()
    check_symmetry_clicked = Signal()
    def __init__(self):
        super().__init__()

        check_symmetry_btn = RoundButton(text="Check Symmetry")
        check_symmetry_btn.clicked.connect(self.check_symmetry_clicked)

        layout = QVBoxLayout()

        layout.addWidget(check_symmetry_btn)

        self.setLayout(layout)
