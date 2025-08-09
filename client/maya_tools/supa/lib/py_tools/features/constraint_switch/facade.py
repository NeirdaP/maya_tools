
from maya_tools.supa.lib.py_tools.features.constraint_switch._controller import (
    ConstraintSwitchController)
from maya_tools.supa.lib.py_tools.features.constraint_switch._model import (
    ConstraintSwitchModel)
from maya_tools.supa.lib.py_tools.features.constraint_switch._view import (
    ConstraintSwitchMayaWidget)


class ConstraintSwitchToolFacade:
    def __init__(self):
        self._model = ConstraintSwitchModel()
        self._view = ConstraintSwitchMayaWidget()
        self._controller = ConstraintSwitchController(self._model, self._view)

    def run(self):
        self._controller.run()
