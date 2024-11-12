from qtpy.QtWidgets import QDialog
from smks_core.logging import LOGGER, SPACE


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
            LOGGER.info('{}- {}: {}'.format(SPACE, key, value))
