from smks_core.logging import LOGGER, SPACE
from smks_core.utils.python.properties import model_property
from supa.lib.py_tools.pattern_templates.abstract_mvc_package import \
    AbstractMVCController


class ConstraintSwitchController(AbstractMVCController):
    def __init__(self, model, view):
        super(ConstraintSwitchController, self).__init__(model, view)
        self.view.set_controller(self)

        self.print_model()
        self.view.show()

    model_property1 = model_property('model_property1', None)
    model_property2 = model_property('model_property2', None)
