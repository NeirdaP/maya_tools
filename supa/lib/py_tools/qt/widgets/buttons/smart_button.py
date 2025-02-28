from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QPushButton

from smks_core.src.logging import LOGGER
from supa.lib.py_tools.qt.utils import get_tool_tip
from smks_core.src.python.functions import (get_nice_name_from_function,
                                            get_icon_name_from_function)
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class SmartButton(QPushButton):
    """Smart Button."""

    def __init__(self, callback=None, icon=-1, label=-1, *args, **kwargs):
        """
        Constructor
        Args:
            callback: optional callback to connect to the clicked event
            icon: set to -1 for auto
            label: set to -1 for auto
            *args:
            **kwargs:
        """
        self._callback = None
        self._icon = icon
        self._label = label

        super().__init__(*args, **kwargs)
        self.enable_icon()

        if callback:
            self.subscribe(callback)

    @property
    def callback(self):
        if not self._callback:
            raise ValueError(f'Expected a callback, got {self._callback}')
        return self._callback

    @property
    def nice_name(self):
        return get_nice_name_from_function(self.callback)

    @property
    def valid_text(self):
        if self._label == -1:
            return self.nice_name
        elif isinstance(self._label, str):
            return self._label
        else:
            raise ValueError(f'Expected a label, got {self._label}')

    @property
    def valid_tooltip(self):
        return get_tool_tip(self.callback)

    @property
    def valid_icon(self):
        if isinstance(self._icon, QIcon):
            return self._icon
        elif isinstance(self._icon, str):
            return SmartIcon(self._icon)
        elif self._icon == -1:
            if self._callback:
                icon_name = get_icon_name_from_function(self.callback)
                return SmartIcon(icon_name)
            else:
                return None
        else:
            raise ValueError(f'Expected an icon, got {self._icon}')

    def enable_icon(self):
        icon = self.valid_icon
        if icon:
            self.setIcon(icon)

    def enable_label(self):
        if self._label:
            self.setText(self.valid_text)

    def enable_tooltip(self):
        if self.valid_tooltip:
            self.setToolTip(self.valid_tooltip)

    def subscribe(self, callback):
        LOGGER.warning('Deprecated behavior, please use Qt Signals instead.')
        if self._callback:
            raise RuntimeError(f'A callback has already subscribed: '
                               f'{self.callback}')
        if not callable(callback):
            raise ValueError(f'Expected a callable function, got {callback}')
        self._callback = callback

        self.enable_icon()
        self.enable_label()
        self.enable_tooltip()

        self.clicked.connect(self.callback)
