from qtpy import QtCore, QtGui, QtWidgets

from ...spl_utilities_lib.spl_windowUtilities import spl_windowUt as wut
from ...spl_commands_lib.spl_commands         import spl_commands as cmdSPL

class spl_researchWidget(QtWidgets.QWidget):
    def __init__(self, *args):
        self.parent        = args[0]

        super(spl_researchWidget, self).__init__(None)
        self.size_wh       = self.parent.size()
        self.layout_main   = wut().create_QHBLayoutTop(self, self.size_wh.width())
        self.layout_main.setContentsMargins(20,10,20,10)

        self.wid_lineSearch = wut().create_lineEdit(0)
        self.layout_main.addWidget(QtWidgets.QLabel('Research  :  '))
        self.layout_main.addWidget(self.wid_lineSearch)

        self.wid_lineSearch.textChanged.connect(lambda : cmdSPL().isolate_pose(self.parent))