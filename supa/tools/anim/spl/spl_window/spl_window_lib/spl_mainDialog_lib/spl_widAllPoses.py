from PySide import QtCore, QtGui

from spl_window.spl_utilities_lib.spl_windowUtilities import spl_windowUt as wut
from spl_window.spl_commands_lib.spl_commands import spl_commands as cmdSPL

class spl_widAllPoses(QtGui.QWidget):
    def __init__(self, *args):
        self.parent        = args[0]
        super(spl_widAllPoses, self).__init__(self.parent)
        self.size_wh       = self.parent.size()
        self.l_marge, self.r_marge = 15, 25

        self.layout_poses = QtGui.QVBoxLayout()
        self.layout_poses.setSpacing(5)
        self.layout_poses.setAlignment(QtCore.Qt.AlignTop)
        self.layout_poses.setContentsMargins(self.l_marge, 5, self.r_marge, 5)
        self.setLayout(self.layout_poses)


    def create_widget(self):
        cmdSPL().reload_poses(self.parent)
        cmdSPL().isolate_pose(self.parent)