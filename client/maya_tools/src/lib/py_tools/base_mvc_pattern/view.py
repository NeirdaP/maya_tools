from qtpy.QtWidgets import QVBoxLayout, QWidget

from smks_core.src.qt.dialogs.maya_widget import MayaWidget
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class BaseMVCMayaWidget(MayaWidget):
    ui_name = 'abstract_mvc_dialog'
    icon_name = 'tool'

    def __init__(self):
        super().__init__()
        raise DeprecationWarning('Something is wrong with this')
        self.setLayout(QVBoxLayout())
        self.setWindowIcon(SmartIcon(self.icon_name))
        self.widget = None


class BaseMVCWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
