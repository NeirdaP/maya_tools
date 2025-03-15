from typing import Union, Callable

from qtpy.QtCore import Signal
from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QPushButton, QWidget

from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class SmartButton(QPushButton):
    """Smart Button."""

    def __init__(self,
                 icon: Union[QIcon, str]=None,
                 icon_color=None,
                 text: str=None,
                 signal: Signal=None,
                 callback: Callable=None,
                 parent: QWidget=None):
        """
        Constructor
        Args:
            icon:
            text:
            parent:
        """
        super().__init__(text=text, parent=parent)
        if icon:
            if isinstance(icon, str):
                icon = SmartIcon(icon, color=icon_color)
            self.setIcon(icon)

        if signal:
            self.clicked.connect(signal.emit)

        if callback:
            self.clicked.connect(callback)
