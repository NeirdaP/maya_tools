import traceback
import maya.OpenMayaUI
import shiboken
from qtpy import QtGui, QtWidgets
from supa.lib.py_tools.qt.dialogs import name_ui

# reload(name_ui)

try:
    def get_main_window():
        ptr = maya.OpenMayaUI.MQtUtil.mainWindow()
        main_window = shiboken.wrapInstance(long(ptr), QtWidgets.QMainWindow)
        return main_window

    def show():
        my_instance = name_ui.NameDialog(parent=get_main_window())
        my_instance.show()
        my_instance.raise_()
        return my_instance

    show()

except Exception:
    traceback.print_exc()
