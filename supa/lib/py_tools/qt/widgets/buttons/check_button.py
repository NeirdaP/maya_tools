from typing import Union

from qtpy.QtCore import Signal
from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QWidget

from supa.lib.py_tools.qt.widgets.buttons.expanding_button import \
    ExpandingButton


class CheckButton(ExpandingButton):
    def __init__(self, icon: Union[QIcon, str]=None,
                 icon_color=None,
                 text: str=None,
                 signal: Signal=None,
                 parent: QWidget=None):
        super().__init__(icon=icon, icon_color=icon_color, text=text,
                         signal=signal, parent=parent)
        self.setCheckable(True)

