from smks_core.logging import LOGGER

from supa.lib.py_tools.features.pymonk.model.base_pymonk_model import \
    BasePymonkModel


class LimbsGraphModel(BasePymonkModel):

    def __init__(self):
        super(LimbsGraphModel, self).__init__()
        self.user_attributes_dict = {}
