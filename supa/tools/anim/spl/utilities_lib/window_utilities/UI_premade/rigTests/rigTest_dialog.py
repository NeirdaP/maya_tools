### ---------------------------- ###
###        Rig-Test Dialog       ###
### ---------------------------- ###
### Add Warning and Comment      ###
### after character rigTest      ###
### ____________________________ ###
### Use .bat file to open window ###
### ---------------------------- ###

import sys
import inspect
import os

def source_folder():
    filename   = inspect.getsourcefile(lambda: 0)
    filepath   = os.path.dirname(os.path.abspath(filename))
    folderpath = filepath.replace('\\window_utilities\\rigTests', '')
    sys.path.append(os.path.dirname(os.path.abspath(folderpath)))
source_folder()

from PySide import QtGui, QtCore
import rigTest_widget
import utilities_lib.commands_utilities.window_utilities
wut = utilities_lib.commands_utilities.window_utilities.window_utilities()

class rigTest_dial(QtGui.QDialog):
    def __init__(self):
        super(rigTest_dial, self).__init__(parent=None)
        self.layout_main = wut.create_qvbLayoutWParent(0,[0,0,0,0], self)
        self.wid_main = rigTest_widget.rigTest_widget()
        self.layout_main.addWidget(self.wid_main)

def run():
    # Create a Qt application
    app = QtGui.QApplication(sys.argv)
    # Create a Label and show it
    awui = rigTest_dial()
    awui.show()
    # Enter Qt application main loop
    app.exec_()
    sys.exit()

if __name__ == "__main__":
    run()