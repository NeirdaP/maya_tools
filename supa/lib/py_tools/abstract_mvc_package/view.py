from qtpy.QtWidgets import QVBoxLayout, QWidget

from supa.lib.py_tools.qt.dialogs.maya_dialog import MayaDialog
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class AbstractMVCDialog(MayaDialog):
    ui_name = 'abstract_mvc_dialog'
    icon_name = 'tool'

    def __init__(self):
        super().__init__()
        self.setLayout(QVBoxLayout())
        self.setWindowIcon(SmartIcon(self.icon_name))
        self.widget = None


class AbstractMVCWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
