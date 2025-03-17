from typing import Union, Callable

from qtpy.QtCore import Signal
from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QWidget

from smks_core.src.logging import LOGGER
from supa.lib.py_tools.qt.styles.enums import (CssColor, CssWidth,
                                               CssBorderStyle, CssCorner)
from supa.lib.py_tools.qt.styles.style_mixin import StyleMixin
from supa.lib.py_tools.qt.widgets.buttons.expanding_button import (
    ExpandingButton)


class CheckButton(StyleMixin, ExpandingButton):
    _widget_type = 'QPushButton'

    # General
    _padding = 5
    _background_color = CssColor.BACKGROUND
    _outline_width = CssWidth.OUTLINE
    _outline_style = CssBorderStyle.SOLID
    _outline_color = CssColor.OUTLINE
    _radius: int = CssCorner.RADIUS

    # Hover
    _hover_background_color = CssColor.BACKGROUND_HOVERED

    # Checked
    _checked_background_color = CssColor.BACKGROUND_CHECKED
    _checked_outline_width = CssWidth.OUTLINE_CHECKED
    _checked_outline_style = CssBorderStyle.SOLID
    _checked_outline_color = CssColor.OUTLINE_CHECKED

    # Marked
    _marked_background_color = CssColor.BACKGROUND_MARKED
    _marked_outline_width: int = CssWidth.OUTLINE_MARKED
    _marked_outline_style: str = CssBorderStyle.SOLID
    _marked_outline_color = CssColor.OUTLINE_MARKED
    _marked_text_color = CssColor.TEXT_MARKED

    def __init__(self, icon: Union[QIcon, str] = None,
                 icon_color=None,
                 text: str = None,
                 signal: Signal = None,
                 callback: Callable = None,
                 parent: QWidget = None):
        super().__init__(icon=icon, icon_color=icon_color, text=text,
                         signal=signal, callback=callback, parent=parent)
        self.setCheckable(True)

        if signal:
            self.toggled.connect(signal.emit)

        if callback:
            self.toggled.connect(callback)

        self.set_clickable(True)

    @property
    def main_signal(self) -> Signal:
        """Get the main signal for this widget"""
        return self.toggled

    def set_marked(self, marked: bool):
        LOGGER.info(f'Settings {self} as marked.')
        self.setChecked(False)
        super().set_marked(marked)

    def mousePressEvent(self, event):
        """Ignore clicks if button is set to non-clickable."""
        if self._clickable:
            if self._marked:
                LOGGER.info(f'Unmarking {self}')
                self.set_marked(False)
            # self.set_marked(False)
            # self.update_style()
            super().mousePressEvent(event)
        else:
            event.ignore()
