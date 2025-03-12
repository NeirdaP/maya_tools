from typing import Union

from qtpy.QtCore import Signal
from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QWidget

from supa.lib.py_tools.qt.widgets.buttons.expanding_button import \
    ExpandingButton


class CheckButton(ExpandingButton):
    def __init__(self, icon: Union[QIcon, str] = None,
                 icon_color=None,
                 text: str = None,
                 signal: Signal = None,
                 parent: QWidget = None):
        super().__init__(icon=icon, icon_color=icon_color, text=text,
                         signal=signal, parent=parent)
        self.setCheckable(True)
        self._clickable = True  # Custom flag to track clickability

    def set_clickable(self, clickable: bool):
        """Enable or disable the button without changing its appearance."""
        self._clickable = clickable

        if clickable:
            self.setStyleSheet("")  # Reset to default style
        else:
            self.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                }
                QPushButton:hover {
                    background-color: transparent; /* No hover effect */
                }
            """)

    def mousePressEvent(self, event):
        """Ignore clicks if button is set to non-clickable."""
        if self._clickable:
            super().mousePressEvent(event)
        else:
            event.ignore()


