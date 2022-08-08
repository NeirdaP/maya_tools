from smks_core.logging import LOGGER, SPACE


class AbstractMVCController(object):
    def __init__(self, model, view):
        super(AbstractMVCController, self).__init__()
        self._model = model
        self._view = view

    @property
    def model(self):
        return self._model

    @property
    def view(self):
        return self._view

    def print_model(self):
        LOGGER.info('self.model: {}'.format(self.model))
        for key, value in self.model.__dict__.iteritems():
            LOGGER.info('{}- {}: {}'.format(SPACE, key, value))
