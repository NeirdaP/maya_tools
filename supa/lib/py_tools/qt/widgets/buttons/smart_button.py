from PySide2.QtCore import QMetaMethod, QMetaObject
from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QPushButton

from smks_core.logging import LOGGER
from supa.lib.py_tools.qt.tools import get_nice_name, get_tool_tip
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

        if callback:
            self.subscribe(callback)

    @property
    def callback(self):
        if not self._callback:
            raise ValueError(f'Expected a callback, got {self._callback}')
        return self._callback

    @property
    def nice_name(self):
        return get_nice_name(self.callback)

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
        elif self._icon == -1:
            callback_name = self.callback.__name__
            if callback_name[0] == '_':
                callback_name = callback_name[1:]
            return SmartIcon(callback_name)
        else:
            raise ValueError(f'Expected an icon, got {self._icon}')

    def enable_icon(self):
        if self._icon:
            self.setIcon(self.valid_icon)

    def enable_label(self):
        if self._label:
            self.setText(self.valid_text)

    def enable_tooltip(self):
        if self.valid_tooltip:
            self.setToolTip(self.valid_tooltip)

    # def clicked(self, *args, **kwargs):
    #     LOGGER.info(f'args: {args}')
    #     LOGGER.info(f'kwargs: {kwargs}')
    #     LOGGER.info(f'self.callback: {self.callback}')
    #
    #     super().clicked(*args, **kwargs)

    def subscribe(self, callback):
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
