from smks_core.src.smks_utils.python.properties import model_property
from maya_tools.src.lib.py_tools.abstract_mvc_package.base_mvc_controller import BaseMVCController


class LocalAxeSettingsController(BaseMVCController):
    def __init__(self, model, view):
        super(LocalAxeSettingsController, self).__init__(model, view)
        self.view.set_controller(self)

        self.print_model()
        self.view.show()

    show_local_axes = model_property('show_local_axes', True)
