"""Skin Tools Module."""
from functools import partial

from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QPushButton)

from smks_core.logging import LOGGER


class SkinProxyCopyWidget(QWidget):
    """Skin Tools."""

    ui_name = 'SkinTools'
    surface_association_text_signal = Signal(str)

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        self._controller = None
        self.setLayout(QVBoxLayout())


    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        """
        Set self._controller with given controller and transmit it to any
        attribute that requires it to function.
        Args:
            controller: controller instance

        Returns:

        """
        self._controller = controller
        skin_proxies = controller.get_skin_proxy_items()
        for proxy in skin_proxies:
            proxy_name = proxy.shortName()
            if proxy_name.endswith('_skin_proxy_geo'):
                nice_name = proxy_name[:-15]
            else:
                nice_name = proxy_name
            button = QPushButton(f'Skin as {nice_name}')
            button.setToolTip(f'Copy skin weights from {proxy_name} onto '
                              f'selected items.')
            LOGGER.info(f'proxy: {proxy}')
            # callback = lambda p=proxy: controller.copy_skin_from_proxy(p)
            callback = partial(controller.copy_skin_from_proxy, proxy)
            button.clicked.connect(callback)
            self.layout().addWidget(button)
        self.layout().addStretch()
