# from qtpy import QtWidgets
# from supa.lib.py_tools.qt.style import Style
from . import round_buttons

DEFAULT_TEXT_COLOR = 'dark grey'
DEFAULT_FONT = 'bold'


class OkButton(round_buttons.GreenButton):
    def __init__(self, callback=None, label='Ok', *args, **kwargs):
        super(OkButton, self).__init__(callback, label=label, *args, **kwargs)
        # if callback:
        #     self.clicked.connect(callback)
        # self.setStyleSheet(Style.get_style(
        #     bg_color='green', text_color=DEFAULT_TEXT_COLOR,
        #     font=DEFAULT_FONT))


class CancelButton(round_buttons.RedButton):
    def __init__(self, callback=None, label='Cancel', *args, **kwargs):
        super(CancelButton, self).__init__(
            callback, label=label, *args, **kwargs)
        # if callback:
        #     self.clicked.connect(callback)
        # self.setStyleSheet(Style.get_style(
        #     bg_color='red', text_color=DEFAULT_TEXT_COLOR, font=DEFAULT_FONT))
