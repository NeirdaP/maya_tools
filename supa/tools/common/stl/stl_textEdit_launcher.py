import inspect
import os
import sys

from qtpy import QtWidgets

filePath  = inspect.getsourcefile(lambda: 0)
path      = os.path.dirname(os.path.abspath(filePath))
sys.path.append(os.path.dirname(os.path.abspath(filePath)))

from .stl_window_lib.stl_textEdit import stl_textEdit

def run():
	# Create a Qt application
	app = QtWidgets.QApplication(sys.argv)
	# Create a Label and show it
	aui = stl_textEdit(path)
	aui.show()
	# Enter Qt application main loop
	app.exec_()
	sys.exit()

if __name__ == "__main__":
	run()
