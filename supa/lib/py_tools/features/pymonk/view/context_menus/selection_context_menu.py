from qtpy import QtCore, QtGui, QtWidgets
from ._base_context_menu import BaseContextMenu
from supa.lib.py_tools.qt.widgets.icons import SmartIcon

CUSTOM_ICON_SIZE = 32


class CustomIconSizeProxyStyle(QtWidgets.QProxyStyle):
    def pixelMetric(self, metric, option, widget=None, *args, **kwargs):
        if metric == QtWidgets.QStyle.PM_SmallIconSize:
            return CUSTOM_ICON_SIZE
        else:
            return QtWidgets.QProxyStyle.pixelMetric(
                self, metric, option, widget)


class SelectContextMenu(BaseContextMenu):
    def __init__(self, items, color=None, *args, **kwargs):
        super(SelectContextMenu, self).__init__(*args, **kwargs)
        self._items = items
        self.setStyle(CustomIconSizeProxyStyle())

        q_palette = self.palette()
        q_brush = q_palette.background()
        q_color = q_brush.color()
        hex_color = q_color.name()

        for item in self.items:
            icon = SmartIcon(item, color=None)
            self.addAction(icon, item)
        self.setStyleSheet(
            '''
            QMenu {border: none; margin: 5px; background: %r;}
            QMenu:hover {}
            ''' % hex_color
        )

    @property
    def items(self):
        return self._items
