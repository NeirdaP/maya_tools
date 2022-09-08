from qtpy import QtWidgets


class Controller():
    def __init__(self, *args, **kwargs):
        super(Controller, self).__init__(*args, **kwargs)

        self.view = View(self)

    def my_callback(self):
        print('I know Kung Fu')


class View(QtWidgets.QDialog):
    def __init__(self, controller, *args, **kwargs):
        super(View, self).__init__(*args, **kwargs)
        self.controller = controller
        btn = QtWidgets.QPushButton('Mon Super Bouton')
        btn.clicked.connect(self._my_callback)

    def _my_callback(self):
        self.controller.my_callback()
