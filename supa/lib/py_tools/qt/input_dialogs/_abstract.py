from qtpy import QtWidgets
try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance
from maya.OpenMayaUI import MQtUtil


class _MayaInputDialog(QtWidgets.QInputDialog):
    def __init__(self, parent=None):
        super(_MayaInputDialog, self).__init__()

    @property
    def maya_window(self):
        maya_main_window_ptr = MQtUtil.mainWindow()

        self._maya_window = wrapInstance(
            long(maya_main_window_ptr), QtWidgets.QMainWindow)
        # Important that it's QMainWindow, and not QWidget/QDialog
        return self._maya_window
