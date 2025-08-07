from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QWidget, QHBoxLayout, QLabel, QCheckBox,
                            QDoubleSpinBox, QAbstractSpinBox)


class ShapeScaleWidget(QWidget):
    manual_scale_changed = Signal(float)
    auto_scale_changed = Signal(bool)

    def __init__(self, label='Scale:', parent=None):
        super().__init__(parent=parent)
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        auto_button = QCheckBox('Auto', parent=self)
        auto_button.stateChanged.connect(self._handle_state_changed)

        scale_spin_box = QDoubleSpinBox(parent=self)
        scale_spin_box.setButtonSymbols(QAbstractSpinBox.NoButtons)
        scale_spin_box.setDecimals(5)
        scale_spin_box.valueChanged.connect(self.manual_scale_changed.emit)

        main_layout.addWidget(QLabel(label, parent=self))
        main_layout.addWidget(auto_button)
        main_layout.addWidget(scale_spin_box)
        main_layout.addStretch()

        self.setLayout(main_layout)

    def _handle_state_changed(self, state: bool):
        self._scale_spin_box.setDisabled(state)
        self.auto_scale_changed.emit(state)
