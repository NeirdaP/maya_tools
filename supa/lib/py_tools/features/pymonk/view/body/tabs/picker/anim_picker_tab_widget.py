from supa.lib.py_tools.features.pymonk.view.body.tabs._abstract_tab_widget\
    import AbstractTabWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.picker.\
    anim_picker_buttons_widget import AnimPickerButtonsWidget
from supa.lib.py_tools.features.pymonk.view.body.tabs.picker.\
    picker_graph_widget import PickerGraphWidget


class AnimPickerTabWidget(AbstractTabWidget):
    tab_label = 'Picker'

    def __init__(self, scene, parent=None):
        super().__init__(parent=parent)

        self.graph: PickerGraphWidget = PickerGraphWidget(scene, parent=self)
        self.buttons_widget = AnimPickerButtonsWidget()

        self.layout().addWidget(self.graph)
        self.layout().addWidget(self.buttons_widget)

    def set_controller(self, controller):
        super().set_controller(controller)
        self.graph.set_model(self.model.picker)
