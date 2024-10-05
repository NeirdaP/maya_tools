from PySide2.QtWidgets import QComboBox


class AbstractComboBox(QComboBox):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._controller = None
        self.items = []

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    def set_controller(self, controller):
        self._controller = controller

    # def get(self):
    #     value = self.items[self.currentIndex()]
    #     if value == 'none':
    #         return None
    #     else:
    #         return value

    def initialize(self, index=None):
        if not self.items:
            return None

        if index is None:
            index = 0
        self.setCurrentIndex(index)
        value = self.get()
        return value
