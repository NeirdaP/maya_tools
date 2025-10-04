from qtpy.QtWidgets import QPushButton


class ToolButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setProperty("thumb", True)
        self.setFixedSize(45, 40)
