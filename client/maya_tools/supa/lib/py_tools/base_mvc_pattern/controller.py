from qtpy.QtWidgets import QDialog
from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER
from supa.lib.py_tools.base_mvc_pattern.model import BaseMVCModel


class BaseMVCController(object):
    def __init__(self, model, view: QDialog):
        object.__init__(self)
        self._model = model
        self._view = view

    @property
    def model(self) -> BaseMVCModel:
        return self._model

    @property
    def view(self):
        return self._view

    def print_model(self):
        LOGGER.info(f'self.model: {self.model}')
        for key, value in self.model.__dict__.items():
            LOGGER.info(f'{get_(1)}- {key}: {value}')
