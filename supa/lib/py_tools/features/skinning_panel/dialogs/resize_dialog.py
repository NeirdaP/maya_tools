from PySide2.QtCore import Qt
from PySide2.QtWidgets import QDialog, QVBoxLayout

from supa.lib.py_tools.qt.widgets import resize_controller_ui


class ResizeDialog(QDialog):
    """Controller Resize."""

    def __init__(self, parent=None):
        """."""
        super(ResizeDialog, self).__init__(
            parent=parent,
            f=Qt.WindowStaysOnTopHint | Qt.WindowCloseButtonHint)
        self.setWindowTitle("Resize shapes")
        self.setModal(False)

        layout = QVBoxLayout()

        layout.addWidget(
            resize_controller_ui.ResizeControllerLayout())
        self.setLayout(layout)
