from smks_core.src.pymonk.maya.pymonk_maya_model import \
    PymonkMayaModel
from supa.lib.py_tools.shared_controllers.skin_view_controller import (
    SkinViewController)


class PymonkMayaViewController(PymonkMayaModel):
    def __init__(self, model, view):
        super().__init__()
        self.skin_controller = SkinViewController(model, view)
