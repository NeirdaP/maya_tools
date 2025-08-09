from maya_tools.supa.lib.py_tools.features.master_key._controller import (
    MasterKeyController)
from maya_tools.supa.lib.py_tools.features.master_key._model import MasterKeyModel
from maya_tools.supa.lib.py_tools.features.master_key._view import MasterKeyMayaWidget


class MasterKeyToolFacade:
    def __init__(self):
        self._model = MasterKeyModel()
        self._view = MasterKeyMayaWidget()
        self._controller = MasterKeyController(self._model, self._view)

    def run(self):
        self._view.show()
