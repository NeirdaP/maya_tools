"""Create From Loops Ui Module."""
from qtpy.QtCore import Qt
from qtpy.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                               QPushButton)

from smks_core.src.logging import LOGGER
from smks_core.src.maya.rigging.smart_create import Mode

from smks_core.src.qt.dialogs.input_dialogs.name_input_dialog import (
    NameInputDialog)
from smks_core.src.python.functions import (get_nice_name_from_function,
                                            get_tool_tip_from_function)
from smks_core.src.qt.blocks.resize_controller_layout import (
    ResizeControllerLayout)


class RiggingNameInputDialog(NameInputDialog):
    def __init__(self, prefilled_name, label_text='Please enter a base name',
                 option_label=None, parent=None):
        super().__init__(name=prefilled_name, label_text=label_text,
                 option_label=option_label, parent=parent)


class ResizeDialog(QDialog):
    """Controller Resize."""

    def __init__(self, parent=None):
        """."""
        # super(ResizeDialog, self).__init__(
        #     parent=parent,
        #     f=QtCore.Qt.WindowStaysOnTopHint | QtCore.Qt.WindowCloseButtonHint)
        super().__init__(parent=parent)
        self.setWindowTitle("Resize shapes")
        self.setModal(False)
        self.setLayout(ResizeControllerLayout())


class MessageDialog(QDialog):
    """Display Message Dialog."""

    def __init__(self, message, parent=None):
        """."""
        super().__init__(parent=parent)

        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setStyleSheet(
            "QLabel {color: black; font: bold}"
            "QPushButton "
            "{background-color: springGreen; color: black; font: bold}")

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

        self.setStyleSheet(
            "QDialog {background-color: #fff176}"
            "QLabel {color: black; font: bold}"
            "QPushButton "
            "{background-color: springGreen; color: black; font: bold}")
        LOGGER.warning(message)


class ErrorDialog(MessageDialog):
    """Error Dialog."""

    def __init__(self, message, parent=None):
        """."""
        super().__init__(message=message, parent=parent)

        self.setStyleSheet(
            "QDialog {background-color: #ff6f00}"
            "QLabel {color: black; font: bold}"
            "QPushButton "
            "{background-color: springGreen; color: black; font: bold}")
        LOGGER.error(message)
