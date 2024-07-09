from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.pymonk_maya_controller\
    import PymonkMayaController
from supa.lib.py_tools.qt.maya_panels import close_node_editors_windows
from supa.lib.py_tools.shared_controllers.skin_view_controller import (
    SkinViewController)


class PymonkMayaViewController(PymonkMayaController):
    def __init__(self, model, view):
        super().__init__()
        self.skin_controller = SkinViewController(model, view)

    @staticmethod
    def close_node_editor():
        close_node_editors_windows()
