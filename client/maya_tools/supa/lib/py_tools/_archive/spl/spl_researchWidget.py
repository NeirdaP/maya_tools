from qtpy import QtGui, QtWidgets

from maya_tools.supa.lib.py_tools.spl import spl_windowUtilities
from maya_tools.supa.lib.py_tools.spl import spl_commands

# reload(spl_windowUtilities)
# reload(spl_commands)

# from spl_window.spl_commands_lib.spl_commands import spl_commands as cmdSPL
# from spl_window.spl_utilities_lib.spl_windowUtilities \
# import spl_windowUt as wut


class SplResearchWidget(QtWidgets.QWidget):
    def __init__(self, *args):
        super(SplResearchWidget, self).__init__(None)

        self.parent = args[0]

        self.wut = spl_windowUtilities.SplWindowUt()
        self.size_wh = self.parent.size()

        self.layout_main = self.wut.create_QHBLayoutTop(
            self, self.size_wh.width())
        self.layout_main.setContentsMargins(20, 10, 20, 10)

        research_label = QtWidgets.QLabel('Research  :  ')

        self.wid_lineSearch = self.wut.create_lineEdit(0)
        self.wid_lineSearch.textChanged.connect(self.isolate_pose)

        self.layout_main.addWidget(research_label)
        self.layout_main.addWidget(self.wid_lineSearch)

    def isolate_pose(self):
        spl_commands.SplCommands().isolate_pose(self.parent)
