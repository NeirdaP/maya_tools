import logging
from qtpy import QtWidgets, QtCore
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.qt import color_picker
from supa.tools.lib.py_tools.qt import utils
from supa.tools.lib.py_tools.ui.blocs import resize_controller_ui

# reload(ressources_manager)
# reload(color_picker)
# reload(utils)
# reload(resize_controller_ui)


class SelectionDialog(QtWidgets.QDialog):
    """Selection Dialog."""

    def __init__(self, amount, parent=None):
        """."""
        super(SelectionDialog, self).__init__(parent=parent)

        # self.setModal(True)

        layout = QtWidgets.QVBoxLayout()

        label_layout = QtWidgets.QHBoxLayout()

        amount_label = QtWidgets.QLabel(str(amount))
        amount_label.setStyleSheet('QLabel {color: yellow; font: bold}')

        plural = ' is'
        if amount > 1:
            plural = 's are'
        label = QtWidgets.QLabel(
            ' item{} currently selected.'.format(plural))
        question_label = QtWidgets.QLabel(
            'What do you want to do about the selection?')

        label_layout.addStretch()
        label_layout.addWidget(amount_label)
        label_layout.addWidget(label)
        label_layout.addStretch()

        question_layout = QtWidgets.QHBoxLayout()
        question_layout.addStretch()
        question_layout.addWidget(question_label)
        question_layout.addStretch()

        callbacks = (
            (self.ignore_selection, 'lightblue'),
            (self.create_at_center, 'lime'),
            (self.create_for_each, 'yellow'),
            (self.cancel, 'tomato')
        )
        h_layout = QtWidgets.QHBoxLayout()
        for callback, color in callbacks:
            button = QtWidgets.QPushButton(
                utils.get_nice_name(callback))
            button.clicked.connect(callback)
            button.setToolTip(utils.get_tool_tip(callback))
            button.setStyleSheet('QPushButton {color: %s}' % (color))
            h_layout.addWidget(button)

        layout.addLayout(label_layout)
        layout.addLayout(question_layout)
        layout.addLayout(h_layout)
        self.setLayout(layout)

    def ignore_selection(self):
        """Ignore Selection and create a single item at the World's center."""
        self.done(1)

    def create_at_center(self):
        """Create a single item at the center of all selected items."""
        self.done(2)

    def create_for_each(self):
        """Create and place one new item for each of the currently selected items."""
        self.done(3)

    def cancel(self):
        """Cancel items creation."""
        self.reject()


class ColorDialog(QtWidgets.QDialog):
    """Color Picking Dialog."""

    def __init__(self, parent=None):
        """."""
        super(ColorDialog, self).__init__(parent=parent)

        self.setWindowTitle('Pick a Color')

        layout = QtWidgets.QVBoxLayout()

        color_table = color_picker.ColorPicker()
        color_table.itemClicked.connect(self.accept)

        layout.addWidget(color_table)

        self.setLayout(layout)


class ResizeDialog(QtWidgets.QDialog):
    """Controller Resize."""

    def __init__(self, parent=None):
        """."""
        super(ResizeDialog, self).__init__(
            parent=parent,
            f=QtCore.Qt.WindowStaysOnTopHint | QtCore.Qt.WindowCloseButtonHint)
        self.setWindowTitle("Resize shapes")
        self.setModal(False)

        layout = QtWidgets.QVBoxLayout()

        layout.addWidget(
            resize_controller_ui.ResizeControllerUi())
        self.setLayout(layout)


class MessageDialog(QtWidgets.QDialog):
    """Display Message Dialog."""

    def __init__(self, message, parent=None):
        """."""
        super(MessageDialog, self).__init__(parent=parent)

        self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
        self.setStyleSheet(
            "QLabel {color: black; font: bold}"
            "QPushButton "
            "{background-color: springGreen; color: black; font: bold}"
        )

        layout = QtWidgets.QVBoxLayout()

        label = QtWidgets.QLabel(message)

        self.logger = logging.getLogger(':')
        self.logger.setLevel(logging.INFO)

        button = QtWidgets.QPushButton('Ok')
        button.clicked.connect(self.accept)

        layout.addWidget(label)
        layout.addWidget(button)
        self.setLayout(layout)


class WarningDialog(MessageDialog):
    """Warning Dialog."""

    def __init__(self, message, parent=None):
        """."""
        super(WarningDialog, self).__init__(message=message, parent=parent)

        self.setStyleSheet(
            "QDialog {background-color: #fff176}"
            "QLabel {color: black; font: bold}"
            "QPushButton "
            "{background-color: springGreen; color: black; font: bold}")
        self.logger.warning(message)


class ErrorDialog(MessageDialog):
    """Error Dialog."""

    def __init__(self, message, parent=None):
        """."""
        super(ErrorDialog, self).__init__(message=message, parent=parent)

        self.setStyleSheet(
            "QDialog {background-color: #ff6f00}"
            "QLabel {color: black; font: bold}"
            "QPushButton "
            "{background-color: springGreen; color: black; font: bold}")
        self.logger.error(message)
