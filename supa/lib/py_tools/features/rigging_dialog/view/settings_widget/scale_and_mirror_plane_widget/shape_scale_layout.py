from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QHBoxLayout, QLabel, QCheckBox, QDoubleSpinBox,
                            QAbstractSpinBox)


class ShapeScaleLayout(QHBoxLayout):
    manual_scale_changed = Signal(float)
    auto_scale_changed = Signal(bool)

    def __init__(self, label='Scale:', *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.addWidget(QLabel(label))

        auto_button = QCheckBox('Auto')
        auto_button.stateChanged.connect(self._handle_state_changed)

        scale_spin_box = QDoubleSpinBox()
        scale_spin_box.setButtonSymbols(QAbstractSpinBox.NoButtons)
        scale_spin_box.setDecimals(5)
        scale_spin_box.valueChanged.connect(self.manual_scale_changed.emit)

        self.addWidget(auto_button)
        self.addWidget(scale_spin_box)

        self.addStretch()

    def _handle_state_changed(self, state: bool):
        self._scale_spin_box.setDisabled(state)
        self.auto_scale_changed.emit(state)
