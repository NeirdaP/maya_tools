from . import round_buttons

DEFAULT_TEXT_COLOR = 'dark grey'
DEFAULT_FONT = 'bold'


class OkButton(round_buttons.GreenButton):
    def __init__(self, callback=None, label='Ok', *args, **kwargs):
        super(OkButton, self).__init__(callback, label=label, *args, **kwargs)


class CancelButton(round_buttons.RedButton):
    def __init__(self, callback=None, label='Cancel', *args, **kwargs):
        super(CancelButton, self).__init__(
            callback, label=label, *args, **kwargs)
