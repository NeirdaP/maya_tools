from qtpy.QtWidgets import QVBoxLayout

from maya_tools.supa.lib.py_tools.abstract_mvc_package.view import BaseMVCView
from maya_tools.supa.lib.py_tools.features.facial_panel.facial_panel_widgets.\
    facial_panel_widget import FacialPanelWidget


class FacialPanelDialog(BaseMVCView):
    ui_name = 'facial_dialog'
    icon_name = 'facial'

    def __init__(self):
        super().__init__()
        self.setLayout(QVBoxLayout())
        self.widget = FacialPanelWidget()
        self.layout().addWidget(self.widget)
