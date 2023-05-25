from smks_core.rigging.pymonk.maya_limb.pymonk_maya_controller import \
    PymonkMayaController
from smks_core.utils.python.properties import model_property


class FacialPanelController(PymonkMayaController):
    def __init__(self, model, view):
        super(FacialPanelController, self).__init__()
        self._view = view
        self._model = model
        self.view.set_controller(self)

        self.view.show()

    @property
    def view(self):
        return self._view

    @property
    def model(self):
        return self._model

    replace_result_set = model_property('replace_result_set', None)
    replace_head_children_set = model_property('replace_head_children_set',
                                               None)
    replace_hide_set = model_property('replace_hide_set', None)

    def show_view(self):
        self.view.show()
