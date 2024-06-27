from PySide2.QtCore import Qt
from PySide2.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton


class MessageDialog(QDialog):
    """Display Message Dialog."""

    def __init__(self, message, parent=None):
        """."""
        super(MessageDialog, self).__init__(parent=parent)

        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setStyleSheet(
            "QLabel {color: black; font: bold}"
            "QPushButton "
            "{background-color: springGreen; color: black; font: bold}"
        )

        layout = QVBoxLayout()

        label = QLabel(message)

        button = QPushButton('Ok')
        button.clicked.connect(self.accept)

        layout.addWidget(label)
        layout.addWidget(button)
        self.setLayout(layout)
