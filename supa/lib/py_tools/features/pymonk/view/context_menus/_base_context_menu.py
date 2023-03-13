from qtpy import QtWidgets

from supa.lib.py_tools.qt import utils

from supa.lib.py_tools.qt.smart_widgets import SmartIcon


class BaseContextMenu(QtWidgets.QMenu):
    def __init__(self, *args, **kwargs):
        super(BaseContextMenu, self).__init__(*args, **kwargs)
        self._controller = None

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller

    def _add_actions(self, action_settings):
        for callback, icon_name in action_settings:
            icon = SmartIcon(icon_name)
            if isinstance(callback, str):
                self.addSection(icon, callback)
            else:
                self.addAction(icon, utils.get_nice_name(callback), callback)
