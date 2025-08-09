from qtpy import QtCore, QtGui
from maya_tools.supa.lib.py_tools.spl import spl_windowUtilities
from maya_tools.supa.lib.py_tools.spl import spl_commands

# from spl_window.spl_utilities_lib.spl_windowUtilities import \
# spl_windowUt as wut
# from spl_window.spl_commands_lib.spl_commands import spl_commands as cmdSPL


class SavedItemsWidget(QtWidgets.QWidget):
    def __init__(self, main_widget):
        super(SavedItemsWidget, self).__init__(main_widget)

        self.main_widget = main_widget

        self.wut = spl_windowUtilities.SplWindowUt()

        self.size_wh = self.main_widget.size()
        self.l_marge, self.r_marge = 15, 25

        self.saved_items_layout = QtWidgets.QVBoxLayout()
        self.saved_items_layout.setSpacing(5)
        self.saved_items_layout.setAlignment(QtCore.Qt.AlignTop)
        self.saved_items_layout.setContentsMargins(
            self.l_marge, 5, self.r_marge, 5)

        self.setLayout(self.saved_items_layout)

    def create_widget(self):
        spl_commands.SplCommands().reload_poses(self.main_widget)
        spl_commands.SplCommands().isolate_pose(self.main_widget)
