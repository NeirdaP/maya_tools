from smks_core.utils.python import logging_tools
from . import view


class Controller(object):
    def __init__(self, model):
        super(Controller, self).__init__()
        self.model = model
        self.view = view.View(self, self.model)

    def show(self):
        self.view.show()
