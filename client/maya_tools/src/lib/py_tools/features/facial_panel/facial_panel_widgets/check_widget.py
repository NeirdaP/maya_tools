from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QGridLayout, QLabel,
                            QCheckBox, QHBoxLayout)

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class CheckWidget(QWidget):
    """Check Tab Widget"""
    add_to_results_set_clicked = Signal()
    add_to_head_children_set_clicked = Signal()
    add_to_hide_set_clicked = Signal()
    check_scene_clicked = Signal()

    add_to_results_set_state_changed = Signal(int)
    add_to_head_children_set_state_changed = Signal(int)
    add_to_hide_set_state_changed = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setLayout(QVBoxLayout())

        # Create Result Set Button --------------------------------------------
        set_buttons_layout = QGridLayout()
        self.add_to_result_set_btn = SmartButton(
                icon=SmartIcon('objectSet'),
                signal=self.add_to_results_set_clicked)
        self.add_to_head_children_set_btn = SmartButton(
                icon=SmartIcon('parent'),
                signal=self.add_to_head_children_set_clicked)
        self.add_to_hide_set_btn = SmartButton(
                icon=SmartIcon('visible'),
                signal=self.add_to_hide_set_clicked)

        self.add_to_results_set_cb = QCheckBox()
        self.add_to_results_set_cb.stateChanged.connect(
                self.add_to_results_set_state_changed.emit)

        self.add_to_head_children_set_cb = QCheckBox()
        self.add_to_head_children_set_cb.stateChanged.connect(
                self.add_to_head_children_set_state_changed.emit)

        self.add_to_hide_set_cb = QCheckBox()
        self.add_to_hide_set_cb.stateChanged.connect(
                self.add_to_hide_set_state_changed.emit)

        self.check_scene_btn = SmartButton(icon=SmartIcon('check'))

        settings = ((self.add_to_results_set_cb, self.add_to_result_set_btn),
                    (self.add_to_head_children_set_cb,
                     self.add_to_head_children_set_btn),
                    (self.add_to_hide_set_cb, self.add_to_hide_set_btn))

        i = 0
        for check_box, button in settings:
            replace_label = QLabel('Replace old')
            check_box = QCheckBox()

            stretch_layout = QHBoxLayout()

            stretch_layout.addWidget(replace_label)
            stretch_layout.addStretch()

            set_buttons_layout.addWidget(button, i, 0)
            set_buttons_layout.addWidget(check_box, i, 1)
            set_buttons_layout.addLayout(stretch_layout, i, 2)
            i += 1
        self.layout().addLayout(set_buttons_layout)
        self.layout().addWidget(self.check_scene_btn)
        self.layout().addStretch()
