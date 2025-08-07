# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

import os
import subprocess

try:
    import maya.cmds as cmds
except:
    pass


def open(file_path=None, env=None):
    open_maya(file_path, env)


def open_maya(file_path=None, env=None):
    """
    Launch Maya (open scene if file_path given, sets custom env if given)

    :param str file_path: scene to open
    :param list env: custom environment
    :return:
    """
    maya_exe = os.getenv('MAYA_EXE_PATH', '').replace('/', '\\')
    if not maya_exe: return
    os.chdir(os.path.dirname(maya_exe))
    if file_path:
        subprocess.Popen([maya_exe, file_path], env=env)
    else:
        subprocess.Popen([maya_exe], env=env)


def open_scene(path, force=False):
    """
    Open path in current maya

    :param str path: scene path
    :return:
    """
    from uas.common.ui.qt_abstraction import QMessageBox
    from uas.common.ui.uas_widget import UAS_MessageBox
    if force:
        cmds.file(path, open=True, ignoreVersion=True, force=True)
    else:
        # Check if current scene needs to be saved
        if cmds.file(modified=True, q=True):
            result = UAS_MessageBox(QMessageBox.No).question(None, 'Save Changes', 'Save changes to {}?'.format(
                cmds.file(sceneName=True, q=True) or 'untitled'), QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel)
            if result == QMessageBox.Yes:
                cmds.file(save=True, force=True)
                cmds.file(path, open=True)
            elif result == QMessageBox.No:
                cmds.file(path, open=True, ignoreVersion=True, force=True)
            elif result == QMessageBox.Cancel:
                return
        else:
            cmds.file(path, open=True, ignoreVersion=True, force=True)


def import_file(path):
    """

    :param path:
    :return:
    """
    cmds.file(path, i=True)


def reference_file(path):
    """

    :param path:
    :return:
    """
    import utils
    ext = os.path.splitext(path)[1]
    if ext in ['.ma', '.mb']:
        cmds.file(path, reference=True)
    elif ext in ['.usda', '.usd']:
        from uas.maya import assemblies
        assemblies.create_assembly(path, representation='Full')
    else:
        return


def save_scene():
    """

    :return:
    """
    scene_name = cmds.file(query=True, sceneName=True)
    if scene_name:
        # Ensure the file format fits its extension (find out if there is another way, a better way)
        if scene_name.endswith('.ma'):
            cmds.file(type='mayaAscii')
        elif scene_name.endswith('.mb'):
            cmds.file(type='mayaBinary')
        else:
            raise Exception('File name shall end with .mb or .ma')
    # No else: if the scene name has not been set, the following line will pop a Maya info message box
    cmds.file(save=True, force=True)


def get_current_file_path():
    """

    :return:
    :rtype: str
    """
    return cmds.file(sceneName=True, q=True)


def get_maya_main_window():
    """
    Return Maya's main window

    :return:
    """
    from uas.common.ui.qt_abstraction import QMainWindow

    # for obj in QApplication.topLevelWidgets():
    #     if obj.objectName() == 'MayaWindow':
    #         return obj
    # raise RuntimeError('Could not find MayaWindow instance')
    from maya import OpenMayaUI as omui
    try:
        from shiboken import wrapInstance
    except:
        from shiboken2 import wrapInstance
    mainWindowPtr = omui.MQtUtil.mainWindow()
    return wrapInstance(long(mainWindowPtr), QMainWindow)
