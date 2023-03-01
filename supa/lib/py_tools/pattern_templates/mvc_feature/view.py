from qtpy import QtWidgets
from supa.lib.py_tools.pattern_templates.abstract_mvc_package.view import \
    AbstractMVCDialog
from supa.lib.py_tools.pattern_templates.abstract_mvc_package.view import \
    AbstractMVCWidget


class MVCDialog(AbstractMVCDialog):
    ui_name = 'abstract_mvc_dialog'

    def __init__(self, *args, **kwargs):
        super(MVCDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.widget = MVCWidget()
        self.layout().addWidget(self.widget)


class MVCWidget(AbstractMVCWidget):
    def __init__(self, *args, **kwargs):
        super(AbstractMVCWidget, self).__init__(*args, **kwargs)
