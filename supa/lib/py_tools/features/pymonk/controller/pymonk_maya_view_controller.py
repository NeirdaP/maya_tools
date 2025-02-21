from smks_core.src.pymonk.controllers.pymonk_maya_controller import \
    PymonkMayaController
from supa.lib.py_tools.shared_controllers.skin_view_controller import (
    SkinViewController)


class PymonkMayaViewController(PymonkMayaController):
    def __init__(self, model, view):
        super().__init__()
        self.skin_controller = SkinViewController(model, view)
