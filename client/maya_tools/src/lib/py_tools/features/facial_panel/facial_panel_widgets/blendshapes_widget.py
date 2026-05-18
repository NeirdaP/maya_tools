from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout

# Core - Qt
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class BlendshapesWidget(QWidget):
    connect_blendshape_clicked = Signal()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setLayout(QVBoxLayout())
        self.connect_blendshape_btn = SmartButton(
                text='Connect blendShape',
                signal=self.connect_blendshape_clicked)
        self.layout().addWidget(self.connect_blendshape_btn)
        self.layout().addStretch()
