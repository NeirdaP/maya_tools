from qtpy.QtWidgets import QVBoxLayout

from supa.lib.py_tools.features.pymonk.view.body.tabs._abstract_tab_widget\
    import AbstractTabWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.limbs.\
    limbs_buttons_widget import LimbsButtonsWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.limbs.\
    limbs_graph_widget import LimbsGraphWidget


class LimbsTabWidget(AbstractTabWidget):
    tab_label = 'Limbs'

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.setLayout(QVBoxLayout())
        self.graph = LimbsGraphWidget()
        self.buttons_widget = LimbsButtonsWidget()

        self.layout().addWidget(self.graph)
        self.layout().addWidget(self.buttons_widget)

    def set_controller(self, controller):
        super().set_controller(controller)
        self.graph.set_model(self.model.limbs)
