from qtpy import QtCore
from ._base_context_menu import BaseContextMenu
from supa.lib.py_tools.qt.smart_widgets import SmartIcon


class SelectContextMenu(BaseContextMenu):
    def __init__(self, items, color=None, *args, **kwargs):
        super(SelectContextMenu, self).__init__(*args, **kwargs)
        self._items = items

        for item in self.items:
            icon = SmartIcon(item, color=color)
            icon.pixmap(QtCore.QSize(256, 256))
            self.addAction(icon, item)

    @property
    def items(self):
        return self._items
