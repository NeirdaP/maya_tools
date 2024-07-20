from maya import cmds

from qtpy.QtWidgets import QDialog, QVBoxLayout, QGridLayout, QTextEdit
from qtpy.QtGui import QColor, QTextCursor, QTextCharFormat

from smks_core.logging import LOGGER
from supa.lib.py_tools.features.pymonk.view.dialogs.widgets.progress_bar\
    import ProgressBar

from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton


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

        self.text_edit = QTextEdit(self)
        self.text_edit.setReadOnly(True)

        self.footer_layout = QVBoxLayout()
        self._progress_bar = ProgressBar()
        self.ok_button = SmartButton(label='Ok')
        self.ok_button.subscribe(self.accept)
        self.ok_button.setStyleSheet('QPushButton{background-color: lime; '
                                     'color: black; font: bold}')
        self.footer_layout.addWidget(self.progress_bar)
        self.footer_layout.addWidget(self.ok_button)

        self.layout().addWidget(self.text_edit, 0, 0)
        self.layout().setRowStretch(0, True)

        self.layout().addLayout(self.footer_layout, 1, 0)
        self.layout().setRowStretch(1, False)

    @property
    def progress_bar(self) -> ProgressBar:
        return self._progress_bar

    @property
    def progress(self):
        return self.progress_bar.progress

    @progress.setter
    def progress(self, progress):
        self.progress_bar.progress = progress

    def append_log(self, message, level):
        LOGGER.info(f'level: {level}')
        color = self.get_color_for_level(level)
        # color = QColor('green')
        self.append_colored_text(message, color)

    @staticmethod
    def get_color_for_level(level):
        colors = {"DEBUG"   : QColor("gray"),
                  "INFO": QColor("green"),
                  "WARNING" : QColor("yellow"),
                  "ERROR": QColor("orange"),
                  "CRITICAL": QColor("darkred")}
        return colors.get(level, QColor("black"))

    def append_colored_text(self, message, color):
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
        self.progress_bar.start_progress(max_progress)

    def increment_progress(self):
        progress = self.progress_bar.increment_progress()
        cmds.refresh()
        return progress

    def end(self):
        self.progress_bar.end_progress()
        # self.job_widget.end_job(status)

    def update_progress_bar(self, progress, max_progress, status):
        self.progress_bar.update_progress_bar(progress, max_progress)
        self.job_widget.status = status
