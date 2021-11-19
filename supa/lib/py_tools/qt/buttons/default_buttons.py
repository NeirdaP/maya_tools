from qtpy import QtWidgets
from supa.lib.py_tools.qt.style import Style

DEFAULT_TEXT_COLOR = 'dark grey'
DEFAULT_FONT = 'bold'


class OkButton(QtWidgets.QPushButton):
    def __init__(self, label='Ok', callback=None, *args, **kwargs):
        super(OkButton, self).__init__(label, *args, **kwargs)
        if callback:
            self.clicked.connect(callback)
        self.setStyleSheet(Style.get_style(
            bg_color='green', text_color=DEFAULT_TEXT_COLOR,
            font=DEFAULT_FONT))


class CancelButton(QtWidgets.QPushButton):
    def __init__(self, label='Cancel', callback=None, *args, **kwargs):
        super(CancelButton, self).__init__(label, *args, **kwargs)
        if callback:
            self.clicked.connect(callback)
        self.setStyleSheet(Style.get_style(
            bg_color='red', text_color=DEFAULT_TEXT_COLOR, font=DEFAULT_FONT))
