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
        self.update_style()  # Apply default styles

    def set_clickable(self, clickable: bool):
        """Enable or disable the button without changing its appearance."""
        self._clickable = clickable
        self.update_style()

    def update_style(self):
        """Update the stylesheet based on clickability and checked state."""
        if self._clickable:
            self.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    border: 1px solid #555;
                    color: white;
                    border-radius: 6px;
                    padding: 5px;
                }
                QPushButton:hover {
                    background-color: rgba(255, 255, 255, 0.1); /* Subtle hover */
                }
                QPushButton:checked {
                    background-color: #abaa44;  /* Nice blue for checked state */
                    border: 2px solid #225577;
                    color: white;
                    border-radius: 6px;
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    border: none;
                    color: grey;
                }
                QPushButton:hover {
                    background-color: transparent;
                }
            """)

    def mousePressEvent(self, event):
        """Ignore clicks if button is set to non-clickable."""
        if self._clickable:
            super().mousePressEvent(event)
        else:
            event.ignore()
