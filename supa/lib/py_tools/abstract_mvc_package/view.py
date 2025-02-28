from abc import abstractmethod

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

    def set_controller(self, controller):
        raise DeprecationWarning('Please stop using set_controller method '
                                 'and use signals instead.')
        self.widget.set_controller(controller)


class AbstractMVCWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._controller = None

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    @abstractmethod
    def set_controller(self, controller):
        self._controller = controller
