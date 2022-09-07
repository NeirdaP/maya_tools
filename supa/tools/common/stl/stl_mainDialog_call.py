import inspect
import os
import sys

try:
	from shiboken import wrapInstance
except ImportError:
	from shiboken2 import wrapInstance

from qtpy import QtGui, QtCore, QtWidgets
import maya
from maya import OpenMayaUI as mui
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

filePath  = inspect.getsourcefile(lambda: 0)
path      = os.path.dirname(os.path.abspath(filePath))
pathClean = path.replace('\\', '/')
sys.path.append(os.path.dirname(os.path.abspath(filePath)))

from .stl_window_lib.stl_mainDialog import stl_mainDialog


def maya_win():
	mayaMainWindowPtr = mui.MQtUtil.mainWindow()
	mayaMainWindow = wrapInstance(int(mayaMainWindowPtr), QtWidgets.QMainWindow)
	return mayaMainWindow


def clean_Instance(window, toolName):
	mayaMainWindow = maya_win()

	# Go through main window's children to find any previous instances
	for obj in mayaMainWindow.children():
		if type(obj) == maya.app.general.mayaMixin.MayaQDockWidget:
			# if obj.widget().__class__ == self.__class__: # Alternatively we can check with this, but it will fail if we re-evaluate the class
			try:
				if obj.widget().objectName() == window.__class__.toolName:  # Compare object names
					# If they share the same name then remove it
					print(('Deleting instance {0}'.format(obj)))
					mayaMainWindow.removeDockWidget(obj)  # This will remove from right-click menu, but won't actually delete it! ( still under mainWindow.children() )
					# Delete it for good
					obj.setParent(None)
					obj.deleteLater()
					break
			except:
				pass

def run():
	# Create a Label and show it
	aui = stl_mainDialog(maya_win(), pathClean)
	clean_Instance(aui, 'spread_the_love_dial')
	aui.show()



