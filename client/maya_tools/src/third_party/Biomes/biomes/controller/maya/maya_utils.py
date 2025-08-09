import maya.cmds as cmds


def import_file(file_path, group=None):
    group_reference = False
    if group:
        group_reference = True
    return cmds.file(file_path, i=True, gr=group_reference, gn=group)


def get_maya_version():
    return cmds.about(v=True)


def load_plugin(name, quiet=True):
    cmds.loadPlugin(name, quiet=quiet)


def make_object_path_unique(object_path):
    """
    Makes the given dag path unique
    If a corresponding mesh exists at that location, renames it and redo the process
    :param str object_path: object dag path
    :return: new object path
    :rtype: str
    """
    import re
    if not cmds.objExists(object_path):
        return object_path

    parent_path = object_path.split("|")[:-1]
    base_name = object_path.split("|")[-1]
    regex = r"(\w+)(\d*)$"
    match = re.match(regex, base_name)
    start_string = match.group(1)
    last_int = match.group(2)
    if not last_int:
        last_int = 0
    else:
        last_int = int(last_int)
    last_int += 1
    new_base_name = start_string + str(last_int)
    object_path = "|".join(parent_path) + "|" + new_base_name
    return make_object_path_unique(object_path)


def ensure_group_exists(group_path):

    group = MayaDag(group_path)

    if not group.exists():
        root = group[1]  # first one is '' (the world)
        if not root.exists():
            cmds.group(name=root, world=True, empty=True)
        parent = root
        path = parent
        for name in group[2:]:
            path = parent | name
            if not path.exists():
                cmds.group(name=path[-1], parent=parent, empty=True)
            parent = path
        while path:
            for attr in ('tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz'):
                cmds.setAttr(path + '.' + attr, lock=True)
            path = path.parent()


def get_main_window():
    from maya import OpenMayaUI as omui
    from qtpy import QtWidgets
    from shiboken2 import wrapInstance

    maya_main_window_pointer = omui.MQtUtil.mainWindow()
    maya_window = wrapInstance(int(maya_main_window_pointer), QtWidgets.QWidget)

    return maya_window
