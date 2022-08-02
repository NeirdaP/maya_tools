from smks_core.logging import LOGGER, SPACE
from smks_core.utils.python.properties import model_property
from supa.lib.py_tools.pattern_templates.abstract_mvc_package import \
    AbstractMVCController


class LocalAxeSettingsController(AbstractMVCController):
    def __init__(self, model, view):
        super(LocalAxeSettingsController, self).__init__(model, view)
        self.view.set_controller(self)

        self.print_model()
        self.view.show()

    show_local_axes = model_property('show_local_axes', True)
