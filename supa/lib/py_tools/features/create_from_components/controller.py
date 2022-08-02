from smks_core.logging import LOGGER, SPACE
from smks_core.utils.python.properties import model_property





class CreateFromComponentsController(object):
    def __init__(self, model, view):
        super(CreateFromComponentsController, self).__init__()
        self.model = model
        self.view = view
        self.view.set_controller(self)

        self.print_model()
        self.view.show()





    def print_model(self):
        LOGGER.info('self.model: {}'.format(self.model))
        for key, value in self.model.__dict__.iteritems():
            LOGGER.info('{}: {}'.format(key, value))
        LOGGER.info('{}- {}: {}'.format(SPACE, key, value))



    # @property
    # def base_name(self):
    #     name_dialog = NameInputDialog(
    #         name=self.get_pre_filled_base_name(), parent=self.view)
    #     if name_dialog.exec_():
    #         return name_dialog.textValue()
    #     raise RuntimeError('Aborted by user.')




