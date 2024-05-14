from supa.lib.py_tools.qt.buttons.round_buttons import GreenButton, RedButton

DEFAULT_TEXT_COLOR = 'dark grey'
DEFAULT_FONT = 'bold'


class OkButton(GreenButton):
    def __init__(self, callback=None, label='Ok', *args, **kwargs):
        super().__init__(callback, label=label, *args, **kwargs)


class CancelButton(RedButton):
    def __init__(self, callback=None, label='Cancel', *args, **kwargs):
        super().__init__(callback, label=label, *args, **kwargs)
