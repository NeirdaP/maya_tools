from smks_core.src.python.object_types import check_type
from supa.lib.py_tools.base_mvc_pattern.model import BaseMVCModel


class RigCamModel(BaseMVCModel):

    def __init__(self):
        super().__init__()
        self._add_aim = False

    @property
    def add_aim(self):
        return self._add_aim

    def set_add_aim(self, state: bool):
        check_type(state, bool, 'state')
        self._add_aim = state
