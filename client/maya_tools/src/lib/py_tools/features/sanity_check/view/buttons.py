from qtpy import QtWidgets


class Button(QtWidgets.QPushButton):
    def __init__(self, label, *args, **kwargs):
        super(Button, self).__init__(label, *args, **kwargs)
