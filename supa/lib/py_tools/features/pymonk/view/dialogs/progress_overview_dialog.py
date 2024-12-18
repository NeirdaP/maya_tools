from collections import namedtuple
from enum import Enum

from maya import cmds

from qtpy.QtWidgets import QDialog, QVBoxLayout, QGridLayout, QTextEdit
from qtpy.QtGui import QColor, QTextCursor, QTextCharFormat

from smks_core.logging import LOGGER
from supa.lib.py_tools.features.pymonk.view.dialogs.widgets.progress_bar\
    import ProgressBar

from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton


Setting = namedtuple('Setting',['row', 'stretch'])


class Color(Enum):
    DEBUG = QColor('gray')
    INFO = QColor('lime')
    WARNING = QColor('yellow')
    ERROR = QColor('orange')
    CRITICAL = QColor('darkred')
    DEFAULT = QColor('black')

    @classmethod
    def from_level(cls, level: str) -> QColor:
        """
        Return the QColor associated with the given level, or DEFAULT if the
        level is invalid.
        """
        try:
            return cls[level].value
        except KeyError:
            return cls.DEFAULT.value


class ProgressOverviewDialog(QDialog):
    """
    Custom QDialog with a QProgressBar widget and methods to control it such
    as:
    - start_progress
    - increment_progress
    - end_progress
    - update_progress_bar
    """
    def __init__(self, title: str, view: QDialog):
        super().__init__(parent=view)

        self.setWindowTitle(title)

        self.setLayout(QGridLayout())

        # Header
        self.header_layout = QVBoxLayout()

        self.clear_button = SmartButton(label='Clear')
        self.clear_button.subscribe(self.clear_log)
        self.header_layout.addWidget(self.clear_button)

        # Body
        self.text_edit = QTextEdit(self)
        self.text_edit.setReadOnly(True)

        # Footer
        self.footer_layout = QVBoxLayout()

        self._progress_bar = ProgressBar()
        self.ok_button = SmartButton(label='Ok')
        self.ok_button.subscribe(self.ok_button_clicked)
        self.ok_button.setStyleSheet('QPushButton{background-color: lime; '
                                     'color: black; font: bold}')
        self.footer_layout.addWidget(self.progress_bar)
        self.footer_layout.addWidget(self.ok_button)

        header = Setting(row=0, stretch=False)
        body = Setting(row=1, stretch=True)
        footer = Setting(row=2, stretch=False)
        column = 0

        self.layout().addLayout(self.header_layout, header.row, column)
        self.layout().setRowStretch(header.row, header.stretch)

        self.layout().addWidget(self.text_edit, body.row, column)
        self.layout().setRowStretch(body.row, body.stretch)

        self.layout().addLayout(self.footer_layout, footer.row, column)
        self.layout().setRowStretch(footer.row, footer.stretch)

    @property
    def progress_bar(self) -> ProgressBar:
        return self._progress_bar

    @property
    def progress(self):
        return self.progress_bar.progress

    @progress.setter
    def progress(self, progress):
        self.progress_bar.progress = progress

    def append_log(self, message: str, level: str):
        color = Color.from_level(level)
        self.append_colored_text(message, color)

    def clear_log(self):
        """Clear all logged messages."""
        self.text_edit.clear()

    def ok_button_clicked(self):
        """
        Appends an empty line to the log and calls QDialog.accept to close the
        dialog.
        """
        self.append_log('', '')
        return self.accept()

    def append_colored_text(self, message: str, color):
        """
        Append a new line of text to the QLineEdit widget.
        Args:
            message: message to append
            color: text color
        """
        cursor = self.text_edit.textCursor()
        cursor.movePosition(QTextCursor.End)

        char_format = QTextCharFormat()
        char_format.setForeground(color)

        cursor.setCharFormat(char_format)
        cursor.insertText(message + '\n')
        self.text_edit.setTextCursor(cursor)
        self.text_edit.ensureCursorVisible()

    def start(self, observer, max_progress: int):
        observer.add_handler(self.increment_progress)
        LOGGER.info(f'Setting max_progress to: {max_progress}')
        self.progress_bar.start_progress(max_progress)

    def increment_progress(self):
        progress = self.progress_bar.increment_progress()
        cmds.refresh()
        return progress

    def end(self):
        self.progress_bar.end_progress()

    def update_progress_bar(self, progress, max_progress, status):
        self.progress_bar.update_progress_bar(progress, max_progress)
        self.job_widget.status = status
