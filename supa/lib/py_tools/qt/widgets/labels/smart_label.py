from qtpy.QtWidgets import QLabel

from supa.lib.py_tools.qt.styles.enums import CssColor
from supa.lib.py_tools.qt.styles.style_mixin import StyleMixin


class SmartLabel(StyleMixin, QLabel):
    _widget_type = 'QLabel'

    _padding = None
    _background_color = None

    _outline_width = None
    _outline_color = None
    _hover_background_color = None
    _checked_background_color = None
    _checked_outline_width = None
    _checked_outline_color = None
    _radius = None
    _text_color = CssColor.TEXT

    _marked_background_color = None
    _marked_outline_width = None
    _marked_outline_color = None
    _marked_text_color = CssColor.TEXT_MARKED

    # def __init__(self, parent=None):
    #     super().__init__(parent=parent)
