from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER


class CreateFromComponentsController(object):
    def __init__(self, model, view):
        super().__init__()
        self.model = model
        self.view = view
        self.view.set_controller(self)

        self.print_model()
        self.view.show()

    def print_model(self):
        LOGGER.info('self.models: {}'.format(self.model))
        for key, value in self.model.__dict__.items():
            LOGGER.info(f'{key}: {value}')
        LOGGER.info(f'{SPACE}- {key}: {value}')
