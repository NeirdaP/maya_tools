from supa.lib.py_tools.features.pymonk.model.base_pymonk_model import \
    BasePymonkModel
from supa.lib.py_tools.features.pymonk.model.limbs_graph_model import \
    LimbsGraphModel
from supa.lib.py_tools.features.pymonk.model.guides_graph_model import \
    GuidesGraphModel
from supa.lib.py_tools.features.pymonk.model.picker_graph_model import \
    PickerGraphModel


class PymonkModel(object):
    """
    Meta Model that centralises all different models needed for the different
    Pymonk graph views.
    """

    def __init__(self):
        super(PymonkModel, self).__init__()
        self._limbs_graph_model = LimbsGraphModel()
        self._guides_graph_model = GuidesGraphModel()
        self._animation_picker_graph_model = PickerGraphModel()

    @property
    def limbs(self):
        return self._limbs_graph_model

    @property
    def guides(self):
        return self._guides_graph_model

    @property
    def controllers(self):
        return self._animation_picker_graph_model
