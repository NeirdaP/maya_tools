from __future__ import print_function

from qtpy.QtWidgets import (QMessageBox, QVBoxLayout, QHBoxLayout, QLabel,
                            QDialog)


class MessageBox(QDialog):

    Information = QMessageBox.Information
    Warning = QMessageBox.Warning
    Critical = QMessageBox.Critical

    NoButton = QMessageBox.NoButton
    Ok = QMessageBox.Ok
    Cancel = QMessageBox.Cancel
    No = QMessageBox.No
    Yes = QMessageBox.Yes

    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self._message_box = QMessageBox(parent=None)
        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)

        self.content_layout = QHBoxLayout()
        self.icon_lbl = QLabel(parent=self)
        self.message_lbl = QLabel(parent=self)
        self.content_layout.addWidget(self.icon_lbl, stretch=20)
        self.content_layout.addWidget(self.message_lbl, stretch=80)

        self.buttons_layout = QHBoxLayout()

        self.main_layout.addLayout(self.content_layout)
        self.main_layout.addStretch()
        self.main_layout.addLayout(self.buttons_layout)

        self._message_box.accepted.connect(self.accept)
        self._message_box.rejected.connect(self.reject)

    def setIcon(self, message_box_icon):
        self._message_box.setIcon(message_box_icon)
        self.icon_lbl.setPixmap(self._message_box.iconPixmap())

    def setText(self, message):
        self.message_lbl.setText(str(message))

    def showEvent(self, event):
        super().showEvent(event)
        self.raise_()

    def set_standard_buttons(self, buttons):
        self._message_box.setStandardButtons(buttons)
        while self.buttons_layout.takeAt(0):
            pass

        for btn in self._message_box.buttons():
            self.buttons_layout.addWidget(btn)
            btn.clicked.connect(self.close)
