from qtpy import QtWidgets

from supa.lib.py_tools.abstract_mvc_package.view import AbstractMVCDialog
from supa.lib.py_tools.features.facial_panel.facial_panel_widgets.\
    facial_panel_widget import FacialPanelWidget


class FacialPanelDialog(AbstractMVCDialog):
    ui_name = 'facial_dialog'
    icon_name = 'facial'

    def __init__(self, *args, **kwargs):
        super(FacialPanelDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.widget = FacialPanelWidget()
        self.layout().addWidget(self.widget)
