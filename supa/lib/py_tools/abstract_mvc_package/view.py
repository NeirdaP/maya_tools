from abc import abstractmethod

from qtpy import QtWidgets

from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_widgets as sw


class AbstractMVCDialog(MayaDockableDialog):
    ui_name = 'abstract_mvc_dialog'
    icon_name = 'tool'

    def __init__(self, *args, **kwargs):
        super(AbstractMVCDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.setWindowIcon(sw.SmartIcon(self.icon_name))
        self.widget = None

    def set_controller(self, controller):
        self.widget.set_controller(controller)


class AbstractMVCWidget(QtWidgets.QWidget):
    def __init__(self, *args, **kwargs):
        super(AbstractMVCWidget, self).__init__(*args, **kwargs)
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
