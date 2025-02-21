from qtpy.QtWidgets import QDialog
from smks_core.src.logging import LOGGER, get_


class BaseMVCController(object):
    def __init__(self, model: object, view: QDialog):
        object.__init__(self)
        self._model = model
        self._view = view

    @property
    def model(self):
        return self._model

    @property
    def view(self):
        return self._view

    def print_model(self):
        LOGGER.info('self.models: {}'.format(self.model))
        for key, value in self.model.__dict__.items():
            LOGGER.info(f'{get_(1)}- {key}: {value}')
