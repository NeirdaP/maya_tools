from qtpy.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout
from qtpy.QtGui import QPainter, QPainterPath, QPen, QBrush, QColor
from qtpy.QtCore import Qt, QPoint

from supa.lib.py_tools.qt.buttons.default_buttons import OkButton, CancelButton


class RoundedDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Rounded QDialog Example")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(True)

        # For dragging
        self._dragPos = QPoint()

        # Setup UI
        self.setLayout(QVBoxLayout())

        # layout = QVBoxLayout(self)
        # layout.addWidget(QLabel("This dialog can be moved."))

        # Buttons Layout ------------------------------------------------------
        self.buttons_layout = QHBoxLayout()

        self.accept_button = OkButton(self.accept)
        self.reject_button = CancelButton(self.reject)

        self.buttons_layout.addWidget(self.accept_button)
        # ---------------------------------------------------------------------

    @property
    def background_color(self) -> QColor:
        return Qt.white

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect()
        path = QPainterPath()
        radius = 15  # adjust for desired roundness
        path.addRoundedRect(rect, radius, radius)
        painter.fillPath(path, QBrush(self.background_color))
        pen = QPen(Qt.gray, 2)
        painter.setPen(pen)
        painter.drawPath(path)

    def mousePressEvent(self, event):
        # Record the position where the mouse was pressed.
        if event.button() == Qt.LeftButton:
            self._dragPos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        # Move the dialog by the difference between the new and old positions.
        if event.buttons() & Qt.LeftButton:
            self.move(event.globalPos() - self._dragPos)
            event.accept()
