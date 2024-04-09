from smks_core.maya.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymonk_maya_controller import \
    PymonkMayaController
from supa.lib.py_tools.qt.maya_panels import close_node_editors_windows


class PymonkMayaViewController(PymonkMayaController):
    def __init__(self):
        super().__init__()

    @staticmethod
    def close_node_editor():
        close_node_editors_windows()
