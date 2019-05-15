import inspect
import sys

try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance

from qtpy import QtGui, QtCore, QtWidgets
from maya import OpenMayaUI as mui
import maya.mel as mel

def animUI_run():
    # ---------------------------------------------------------
    ## Source filepath
    filePath = inspect.getsourcefile(lambda: 0)
    clnName  = filePath.replace('\\', '/')
    aui_Path = clnName.replace('/animUI_call.py', '')
    if not aui_Path in sys.path:
        sys.path.append(aui_Path)

    # ---------------------------------------------------------
    ## OPEN UI
    print '\n#####----------- ANIM UI - pyside -----------#####'
    print '#\n# animUI_Path : ', aui_Path
    print '# Openning Anim UI window...\n#'
    mayaMainWindowPtr = mui.MQtUtil.mainWindow()
    mayaMainWindow = wrapInstance(long(mayaMainWindowPtr), QtWidgets.QMainWindow)  # Important that it's QMainWindow, and not QWidget/QDialog

    # Go through main window's children to find any previous instances
    create_window = True
    for obj in mayaMainWindow.children():
        try:
            if obj.widget().objectName() == 'animUI_pyside_dialog':
                if not obj.isVisible():
                    obj.setVisible(True)
                obj.raise_()
                obj.activateWindow()
                create_window = False
                break
        except:
            pass

    if create_window:
        import animUI_window.animUI_window_lib.animUI_dialog as animUI_dialog
        reload(animUI_dialog)
        dial = animUI_dialog.animUI_dialog('animUI_pyside_dialog')
        dial.show(dockable=True)
        mel.eval('source "T:/TOOLZ/SCRIPT/Maya/MAYA_2015/Scripts/SETUP/amSrc.mel";')

    print '#\n#\n#####---- Openning Anim UI  >>  DONE ----#####'
    # ---------------------------------------------------------