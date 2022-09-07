import inspect
import os
import sys

from qtpy import QtGui, QtWidgets

filePath  = inspect.getsourcefile(lambda: 0)
path      = os.path.dirname(os.path.abspath(filePath))
pathClean = path.replace('\\', '/')
sys.path.append(os.path.dirname(os.path.abspath(filePath)))

from .stl_window_lib.stl_mainDialog import stl_mainDialog

def run():
	# Create a Qt application
	app = QtWidgets.QApplication(sys.argv)
	# Create a Label and show it
	aui = stl_mainDialog(None, pathClean)
	aui.show()
	# Enter Qt application main loop
	app.exec_()
	sys.exit()

if __name__ == "__main__":
	run()
