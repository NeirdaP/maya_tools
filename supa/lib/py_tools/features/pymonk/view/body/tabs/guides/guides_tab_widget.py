from qtpy.QtWidgets import QVBoxLayout

from supa.lib.py_tools.features.pymonk.view.body.tabs._abstract_tab_widget\
    import AbstractTabWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.guides.\
    guides_buttons_widget import GuidesButtonsWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.guides.\
    guides_graphics_view import GuidesGraphicsView


class GuidesTabWidget(AbstractTabWidget):
    tab_label = 'Guides'

    def __init__(self, scene, parent=None):
        super().__init__(parent=parent)

        self.setLayout(QVBoxLayout())
        self.graph: GuidesGraphicsView = GuidesGraphicsView(scene, parent=self)
        self.buttons_widget = GuidesButtonsWidget()
        
        self.layout().addWidget(self.graph)
        self.layout().addWidget(self.buttons_widget)

    def set_controller(self, controller):
        super().set_controller(controller)
        self.graph.set_model(self.model.guides)
