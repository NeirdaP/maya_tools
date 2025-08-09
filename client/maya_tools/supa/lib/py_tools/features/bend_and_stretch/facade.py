from maya_tools.supa.lib.py_tools.features.bend_and_stretch._controller import (
    BendAndStretchController)
from maya_tools.supa.lib.py_tools.features.bend_and_stretch._model import (
    BendAndStretchModel)
from maya_tools.supa.lib.py_tools.features.bend_and_stretch._view import (
    BendAndStretchMayaWidget)


class BendAndStretchFacade:

    def __init__(self):
        self._model = BendAndStretchModel()
        self._view = BendAndStretchMayaWidget()
        self._controller = BendAndStretchController(self._model, self._view)

    def run(self):
        self._view.show()
