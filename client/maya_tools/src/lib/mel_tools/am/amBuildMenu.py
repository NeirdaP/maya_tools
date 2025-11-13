import os

from maya import mel

from smks_core.src.maya.ui.panels import get_maya_main_window_name
from smks_core.src.smks_utils.logging import LOGGER


def _exec_mel(path):
    LOGGER.info("exec %r", path)
    mel.eval('source "%s";' % path)


def run():
    import pymel.core as pm
    from . import ui

    # main_maya_window = pm.language.melGlobals['gMainWindow']
    main_maya_window = get_maya_main_window_name()

    LOGGER.info(f'{main_maya_window=}')

    amMenu = 'amMenu'

    if pm.menu(amMenu, q=True, exists=True):
        LOGGER.debug('amMenu already exists. Deleting it...')
        pm.menu(amMenu, e=True, dai=True)
        pm.deleteUI(amMenu, menu=True)
        LOGGER.debug('amMenu deleted')

    amMenu = pm.menu(amMenu, parent=main_maya_window, to=True)

    menus = dict()

    root_folder = os.path.dirname(ui.__file__)
    LOGGER.debug('root_folder: %r', root_folder)

    lib_path = os.path.join(
        os.path.dirname(root_folder), 'librairies', 'amUi_lib.mel').replace("\\", "/")
    _exec_mel(lib_path)

    for folder in os.listdir(root_folder):
        folder_path = os.path.join(root_folder, folder)
        if not os.path.isdir(folder_path):
            continue
        LOGGER.debug('menu folder: %r', folder_path)

        menus[folder_path] = pm.menuItem(
            folder, label=folder, parent=amMenu, sm=True, to=True)
        for root, folders, files in os.walk(folder_path):
            menu = menus.get(root)
            if not menu:
                parent = os.path.dirname(root)
                to_create = [root]
                while len(parent) > 2 and not menu.get(parent):
                    to_create.append(parent)
                    parent = os.path.dirname(parent)
                menu = menu.get(parent) or amMenu
                while to_create:
                    new_menu = to_create.pop(0)
                    label = os.path.basename(new_menu)
                    LOGGER.debug('make menu: %r', new_menu)
                    menu = pm.menuItem(
                        label, label=label.title(), parent=menu, sm=True,
                        to=True)
                    menus[new_menu] = menu

            files.sort()
            for file in files:
                file_path = os.path.join(root, file).replace("\\", "/")

                label = os.path.splitext(os.path.basename(file))[0]

                pm.menuItem(
                    label, label=label.title(), parent=menu, sm=False,
                    command=lambda argument,
                    _file_path=file_path: _exec_mel(_file_path))


if __name__ == '__main__':
    run()
