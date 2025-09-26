from __future__ import print_function

from qtpy import QtWidgets

from maya_tools.src.services._utils import get_tools, index_of_toolbox
from maya_tools.src.services.view.tools_list import ToolsList


class ToolsTab(QtWidgets.QTabWidget):

    def __init__(self, view, parent):
        super().__init__(parent)
        self.view = view
        self.setTabPosition(self.TabPosition.West)

    def rebuild(self):

        while self.count():
            self.removeTab(0)

        for toolbox_name, toolbox in sorted(
                get_tools(), key=lambda x: index_of_toolbox(x[0])):
            self.addTab(ToolsList(self, toolbox_name, toolbox), toolbox_name)
