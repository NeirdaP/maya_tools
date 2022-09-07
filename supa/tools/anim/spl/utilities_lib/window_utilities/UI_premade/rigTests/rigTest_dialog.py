import sys
import inspect
import os


from qtpy import QtGui, QtCore, QtWidgets
from . import rigTest_widget
from supa.tools.anim.spl.utilities_lib.window_utilities import window_utilities

wut = window_utilities.window_utilities()


class rigTest_dial(QtWidgets.QDialog):
    def __init__(self):
        super(rigTest_dial, self).__init__(parent=None)
        self.layout_main = wut.create_qvbLayoutWParent(0,[0,0,0,0], self)
        self.wid_main = rigTest_widget.rigTest_widget()
        self.layout_main.addWidget(self.wid_main)


def run():
    # Create a Qt application
    app = QtWidgets.QApplication(sys.argv)
    # Create a Label and show it
    awui = rigTest_dial()
    awui.show()
    # Enter Qt application main loop
    app.exec_()
    sys.exit()


if __name__ == "__main__":
    run()
