from qtpy.QtCore import Qt
from qtpy.QtWidgets import QLabel


class ToolLabel(QLabel):
    def __init__(self, text, parent=None):
        super().__init__(text, parent=parent)
        self.setMargin(0)
        self.setAlignment(Qt.AlignCenter)
        self.setProperty("thumb", False)
        self.setMaximumSize(45, 40)
        self.setStyleSheet(
            "ToolLabel{font: bold 5pt \"New Century Schoolbook\";}")
