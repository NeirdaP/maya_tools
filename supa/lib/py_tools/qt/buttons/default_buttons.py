from typing import Union

from qtpy.QtCore import Qt, Signal
from qtpy.QtGui import QIcon, QColor
from qtpy.QtWidgets import QWidget

from supa.lib.py_tools.qt.buttons.round_buttons import (GreenButton, RedButton,
                                                        LIGHT_SHIFT)
from supa.lib.py_tools.qt.colors.enums import NiceQColor

DEFAULT_TEXT_COLOR = 'dark grey'
DEFAULT_FONT = 'bold'


class OkButton(GreenButton):
    def __init__(self,
                 bg_color=NiceQColor.GREEN,
                 tx_color=QColor(Qt.green).lighter(LIGHT_SHIFT),
                 icon: Union[QIcon, str] = None,
                 text: str = 'Ok',
                 icon_color=QColor(Qt.green).lighter(LIGHT_SHIFT),
                 signal: Signal = None,
                 parent: QWidget = None):
        super().__init__(bg_color,
                         tx_color=tx_color,
                         icon=icon,
                         icon_color=icon_color,
                         text=text,
                         signal=signal,
                         parent=parent)


class CancelButton(RedButton):
    def __init__(self,
                 bg_color=NiceQColor.RED,
                 tx_color=QColor(Qt.red).lighter(LIGHT_SHIFT),
                 icon: Union[QIcon, str] = None,
                 text: str ='Cancel',
                 icon_color=QColor(Qt.red).lighter(LIGHT_SHIFT),
                 signal: Signal = None,
                 parent: QWidget = None):
        super().__init__(bg_color,
                         tx_color=tx_color,
                         icon=icon,
                         icon_color=icon_color,
                         text=text,
                         signal=signal,
                         parent=parent)
