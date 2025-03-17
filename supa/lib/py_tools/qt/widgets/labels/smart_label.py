from qtpy.QtWidgets import QLabel

from smks_core.src.logging import LOGGER
from supa.lib.py_tools.qt.styles.enums import CssColor
from supa.lib.py_tools.qt.styles.style_mixin import StyleMixin


class SmartLabel(StyleMixin, QLabel):
    _widget_type = 'QLabel'

    _text_color = CssColor.TEXT
    _marked_text_color = CssColor.TEXT_MARKED

    # def __init__(self, parent=None):
    #     super().__init__(parent=parent)

    def setStyleSheet(self, styleSheet):
        LOGGER.info('styleSheet:')
        LOGGER.info(styleSheet)
        super().setStyleSheet(styleSheet)
