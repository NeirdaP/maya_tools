from smks_core.src.python.object_types import check_type
from supa.lib.py_tools.base_mvc_pattern.model import BaseMVCModel


class BendAndStretchModel(BaseMVCModel):

    def __init__(self):
        super().__init__()
        self._bend_and_stretch_splits = 2

    @property
    def bend_and_stretch_splits(self):
        return self._bend_and_stretch_splits

    def set_bend_and_stretch_splits(self, amount: int):
        check_type(amount, int, 'amount')
        if amount < 1:
            raise ValueError(f'Expected at least 1 split, got: {amount}')
        self._bend_and_stretch_splits = amount
