from qtpy.QtWidgets import QWidget, QVBoxLayout


class AbstractTabWidget(QWidget):
    tab_label = 'Abstract'

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._controller = None
        self.graph = None
        self.buttons_widget = None

        self.setLayout(QVBoxLayout())

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    def set_controller(self, controller):
        raise DeprecationWarning('Please stop using this')
        self._controller = controller
        # for widget in (self.graph, self.buttons_widget):
        #     widget.set_controller(controller)

        self.graph.connect_context_menu_signal()
