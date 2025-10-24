from smks_core.src.smks_utils.python.properties import model_property
from maya_tools.src.lib.py_tools.base_mvc_pattern.controller import BaseMVCController


class PykerController(BaseMVCController):
    def __init__(self, model, view):
        super().__init__(model, view)
        self.view.set_controller(self)

        self.print_model()
        self.view.show()

    model_property1 = model_property('model_property1', None)
    model_property2 = model_property('model_property2', None)
