'''
window class
'''
from shiboken2 import wrapInstance
from PySide2.QtWidgets import QWidget
import PySide2.QtCore as QtCore
import maya.OpenMayaUI as omui

from . import icon

class Window(QWidget):

	"""Window class derived from qt QWidget class"""

	def __init__(self, title='New Window', icon_type='', icon_path='', parented_to_maya=True, parent=None):


		if parented_to_maya and not parent:
			parent = self._get_maya_window()

		super(Window, self).__init__(parent=parent)

		self.setWindowFlags(QtCore.Qt.Window)

		self.init_UI(title, icon_type, icon_path)


	def init_UI(self, title, icon_type, icon_path):

		if icon_path:

			self.setWindowTitle(icon.Icon(icon_path))

		elif icon_type:

			self.setWindowIcon(icon.Icon(icon_type=icon_type))

		self.setWindowTitle(title)

	def _get_maya_window(self):

	    """
	    Get the main Maya window as a QtGui.QMainWindow instance
	    @return: QtGui.QMainWindow instance of the top level Maya windows
	    """

	    mayaMainWindowPtr = omui.MQtUtil.mainWindow()
	    mayaMainWindow = wrapInstance(long(mayaMainWindowPtr), QWidget)

	    return mayaMainWindow