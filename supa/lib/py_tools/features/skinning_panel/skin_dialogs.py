from smks_core.logging import LOGGER
from qtpy.QtCore import Qt
from qtpy.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                            QPushButton)
from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt.widgets import resize_controller_ui


class SelectionDialog(QDialog):
    """Selection Dialog."""

    def __init__(self, amount, parent=None):
        """."""
        super().__init__(parent=parent)

        # self.setModal(True)

        self.setLayout(QVBoxLayout())

        label_layout = QHBoxLayout()

        amount_label = QLabel(str(amount))
        amount_label.setStyleSheet('QLabel {color: yellow; font: bold}')

        plural = ' is'
        if amount > 1:
            plural = 's are'
        label = QLabel(f'item{plural} currently selected.')
        question_label = QLabel('What do you want to do about the selection?')

        label_layout.addStretch()
        label_layout.addWidget(amount_label)
        label_layout.addWidget(label)
        label_layout.addStretch()

        question_layout = QHBoxLayout()
        question_layout.addStretch()
        question_layout.addWidget(question_label)
        question_layout.addStretch()

        callbacks = (
            (self.ignore_selection, 'lightblue'),
            (self.create_at_center, 'lime'),
            (self.create_for_each, 'yellow'),
            (self.cancel, 'tomato')
        )
        h_layout = QHBoxLayout()
        for callback, color in callbacks:
            button = QPushButton(utils.get_nice_name(callback))
            button.clicked.connect(callback)
            button.setToolTip(utils.get_tool_tip(callback))
            button.setStyleSheet('QPushButton {color: %s}' % (color))
            h_layout.addWidget(button)

        self.layout().addLayout(label_layout)
        self.layout().addLayout(question_layout)
        self.layout().addLayout(h_layout)


    def ignore_selection(self):
        """Ignore Selection and create a single item at the World's center."""
        self.done(1)

    def create_at_center(self):
        """Create a single item at the center of all selected items."""
        self.done(2)

    def create_for_each(self):
        """
        Create and place one new item for each of the currently selected items.
        """
        self.done(3)

    def cancel(self):
        """Cancel items creation."""
        self.reject()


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


class WarningDialog(MessageDialog):
    """Warning Dialog."""

    def __init__(self, message, parent=None):
        """."""
        super().__init__(message=message, parent=parent)

        self.setStyleSheet("QDialog {background-color: #fff176}"
                           "QLabel {color: black; font: bold}"
                           "QPushButton {"
                           "background-color: springGreen; color: black; "
                           "font: bold}")
        LOGGER.warning(message)


class ErrorDialog(MessageDialog):
    """Error Dialog."""

    def __init__(self, message, parent=None):
        """."""
        super().__init__(message=message, parent=parent)

        self.setStyleSheet("QDialog {background-color: #ff6f00}"
                           "QLabel {color: black; font: bold}"
                           "QPushButton {"
                           "background-color: springGreen; color: black; "
                           "font: bold}")
        LOGGER.error(message)
