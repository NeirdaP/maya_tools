from qtpy.QtWidgets import QVBoxLayout

from maya_tools.src.lib.py_tools.features.facial_panel.facial_panel_widgets.\
    facial_panel_widget import FacialPanelWidget
from smks_core.src.qt.widgets.maya_widget import MayaWidget


class FacialMayaWidget(MayaWidget):
    ui_name = 'facial_dialog'
    icon_name = 'facial'

    def __init__(self):
        super().__init__()
        self.setLayout(QVBoxLayout())
        self.widget = FacialPanelWidget()
        self.layout().addWidget(self.widget)
