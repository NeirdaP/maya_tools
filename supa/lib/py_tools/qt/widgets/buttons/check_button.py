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

        # Todo - Implement setter methods for those style settings
        self._background_color = 'transparent'
        self._outline_width = 1
        self._outline_color = '#555'
        self._hovered_background_color = 'rgba(255, 255, 255, 0.1)'
        self._checked_background_color = '#9c9a35'
        self._checked_outline_width = 2
        self._checked_outline_color = '#F4D03F'
        self._radius = 8
        self._text_color = 'white'

        self.update_style()  # Apply default styles

    @property
    def default_style(self):
        return f"""
                QPushButton {{
                    background-color: {self._background_color};
                    border: none;
                    color: grey;
                }}
                QPushButton:hover {{
                    background-color: {self._background_color};
                }}
                """

    @property
    def clickable_style(self):
        return f"""
                QPushButton {{
                    background-color: {self._background_color};
                    border: {self._outline_width}px 
                     solid {self._outline_color};
                    color: {self._text_color};
                    border-radius: {self._radius}px;
                    padding: 5px;
                }}
                QPushButton:hover {{
                    background-color: {self._hovered_background_color};
                }}
                QPushButton:checked {{
                    background-color: {self._checked_background_color};
                    border: {self._checked_outline_width}px
                     solid {self._checked_outline_color};
                    color: {self._text_color};
                    border-radius: {self._radius}px;
                }}
                """

    def set_clickable(self, clickable: bool):
        """Enable or disable the button without changing its appearance."""
        self._clickable = clickable
        self.update_style()

    def update_style(self):
        """Update the stylesheet based on clickability and checked state."""
        if self._clickable:
            self.setStyleSheet(self.clickable_style)
        else:
            self.setStyleSheet(self.default_style)

    def mousePressEvent(self, event):
        """Ignore clicks if button is set to non-clickable."""
        if self._clickable:
            super().mousePressEvent(event)
        else:
            event.ignore()
