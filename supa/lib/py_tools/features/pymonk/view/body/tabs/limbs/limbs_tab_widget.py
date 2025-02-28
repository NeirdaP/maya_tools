from qtpy.QtWidgets import QVBoxLayout, QGridLayout

from supa.lib.py_tools.features.pymonk.view.body.tabs._abstract_tab_widget\
    import AbstractTabWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.limbs.\
    limbs_buttons_widget import LimbsButtonsWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.limbs.\
    limbs_graph_widget import LimbsGraphWidget
from supa.lib.py_tools.features.pymonk.view.dialogs.widgets.\
    limb_settings_widget import LimbSettingsWidget


class LimbsTabWidget(AbstractTabWidget):
    tab_label = 'Limbs'

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.graph = LimbsGraphWidget(parent=self)
        self.limb_settings_widget = LimbSettingsWidget(parent=self)

        self.setLayout(QVBoxLayout())

        layout = QGridLayout()
        layout.setColumnStretch(0, 1)
        layout.setColumnStretch(1, 0)
        layout.addWidget(self.graph, 0, 0)
        layout.addWidget(self.limb_settings_widget, 0, 1)

        self.layout().addLayout(layout)
        self.layout().addWidget(LimbsButtonsWidget(parent=self))



    def set_controller(self, controller):
        super().set_controller(controller)
        self.graph.set_model(self.model.limbs)
