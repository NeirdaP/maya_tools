from qtpy.QtWidgets import QWidget

from smks_core.src.logging import LOGGER


class SmartDialog(QWidget):

    def get_signals(self):
        LOGGER.info(f'Getting signals from {self}...')
        return {}

    def __repr__(self):
        return self.__class__.__name__
