from qtpy import QtWidgets
from supa.lib.py_tools.qt import utils


class Button(QtWidgets.QPushButton):
    def __init__(
            self,
            check,
            *args,
            **kwargs):
        super(Button, self).__init__(check.name, *args, **kwargs)
        callback = check.run
        self.clicked.connect(callback)
        self.setToolTip(utils.get_tool_tip(callback))
