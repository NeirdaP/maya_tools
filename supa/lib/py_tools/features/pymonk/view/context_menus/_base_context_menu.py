from qtpy import QtWidgets


class BaseContextMenu(QtWidgets.QMenu):
    def __init__(self, *args, **kwargs):
        super(BaseContextMenu, self).__init__(*args, **kwargs)
        self._controller = None

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller
