import inspect
import sys

try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance

from qtpy import QtGui, QtCore, QtWidgets
from maya import OpenMayaUI as mui

def animUI_run():
    # CLEAN UI
    mayaMainWindowPtr = mui.MQtUtil.mainWindow()
    mayaMainWindow = wrapInstance(long(mayaMainWindowPtr), QtWidgets.QMainWindow)  # Important that it's QMainWindow, and not QWidget/QDialog

    # Go through main window's children to find any previous instances
    for obj in mayaMainWindow.children():
        try:
            if obj.widget().objectName() == 'animUI_pyside_dialog':
                # If they share the same name then remove it
                print ('# Deleting instance {0}'.format(obj))
                mayaMainWindow.removeDockWidget(obj)
                # Delete it for good
                obj.setParent(None)
                obj.close()
        except:
            pass
    # ---------------------------------------------------------
    ## CLEAN modules
    init_modules = sys.modules.keys()
    for m in init_modules:
        if 'animUI' in m:
            del (sys.modules[m])
            print 'Delete module ', m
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

    import animUI_window.animUI_window_lib.animUI_dialog as animUI_dialog
    reload(animUI_dialog)
    dial = animUI_dialog.animUI_dialog('animUI_pyside_dialog')
    dial.show(dockable=True)

    print '#\n#\n#####---- Openning Anim UI  >>  DONE ----#####'
