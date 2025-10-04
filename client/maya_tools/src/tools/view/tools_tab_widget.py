# Standard Libraries
from __future__ import print_function

# Qtpy
from qtpy.QtWidgets import QTabWidget


class ToolsTabWdget(QTabWidget):

    def __init__(self, view, parent=None):
        super().__init__(parent=parent)
        self.view = view
        self.setTabPosition(self.TabPosition.West)

    def remove_all_tabs(self):
        while self.count():
            self.removeTab(0)

    def rebuild(self):
        self.addTab()
