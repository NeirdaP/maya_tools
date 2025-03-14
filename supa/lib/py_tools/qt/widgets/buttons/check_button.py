from typing import Union

from qtpy.QtCore import Signal
from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QWidget

from supa.lib.py_tools.qt.styles.style_mixin import StyleMixin
from supa.lib.py_tools.qt.widgets.buttons.expanding_button import (
    ExpandingButton)


class CheckButton(StyleMixin, ExpandingButton):
    _widget_type = 'QPushButton'

    def __init__(self, icon: Union[QIcon, str] = None,
                 icon_color=None,
                 text: str = None,
                 signal: Signal = None,
                 parent: QWidget = None):
        super().__init__(icon=icon, icon_color=icon_color, text=text,
                         signal=signal, parent=parent)
        self.setCheckable(True)
        self.set_clickable(True)

    def set_marked(self, marked: bool):
        super().set_marked(marked)
        self.setChecked(False)

    def mousePressEvent(self, event):
        """Ignore clicks if button is set to non-clickable."""
        if self._clickable:
            super().mousePressEvent(event)
        else:
            event.ignore()
