from qtpy.QtWidgets import QSpinBox


class SmartSpinBox(QSpinBox):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        # self.setMaximumWidth(40)  # Adjust depending on font size
