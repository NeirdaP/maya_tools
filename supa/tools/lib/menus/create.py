import os
import sys
import logging
import pymel.core as pm

print '(module) {}'.format(__name__)

SPACE = ' ' * 4


def get_maya_main_window():
    '''
    Get Maya Main Window Name
    Name of the global variable for the Maya window
    '''
    logging.debug('Detecting Main Maya window...')
    main_maya_window = pm.language.melGlobals['gMainWindow']
    logging.debug('{}main_maya_window: {}'.format(SPACE, main_maya_window))
    return main_maya_window


def create_menu(folder, callbacks=[]):
    ui_path = os.path.join(os.path.dirname(__file__), folder)
    logging.debug('{}ui_path: {}'.format(SPACE, ui_path))

    name_parts = folder.split('_')
    nice_name = '_'.join([n.capitalize() for n in name_parts])
    logging.debug('{}nice_name: {}'.format(SPACE, nice_name))

    menu_name = '__{}__'.format(nice_name)
    logging.debug('{}menu_name: {}'.format(SPACE, menu_name))

    if not os.path.exists(ui_path):
        raise RuntimeError("Given path doesn't exist.")

    # Create supa.tools.lib.py_tools_menu--------------------------------------
    logging.debug(
        "{}Looking for existing menu nammed '{}'...".format(SPACE, menu_name))
    icon_path = os.path.join(
        'L', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', '_sab_data',
        '_config', 'anim_datum_default.png', )
    if pm.menu(menu_name, q=True, exists=True):
        logging.info(
            "{}A menu nammed '{}' already exists. Deleting it...".format(
                SPACE * 2, menu_name))
        pm.menu(menu_name, e=True, dai=True)
        pm.deleteUI(menu_name, menu=True)
        logging.info(
            "{}Previous menu '{}' deleted.".format(SPACE * 3, menu_name))

    logging.debug("{}Creating new menu '{}'...".format(SPACE, menu_name))

    # Build a menu and parent under the Maya Window
    menu_name = pm.menu(
        menu_name,
        parent=get_maya_main_window(),
        to=True,
        familyImage=icon_path)
    logging.debug("{}Created: '{}'".format(SPACE * 2, menu_name))
    # -------------------------------------------------------------------------

    # Read path to get content of supa.tools.lib.py_tools_menu ----------------
    # Reading path directory --------------------------------------------------
    logging.debug("{}Reading ui_path: '{}'...".format(SPACE, ui_path))
    rootMenu = menu_name

    # get menu path parts
    ui_path_parts = ui_path.split(os.path.sep)
    logging.debug('{}ui_path_parts:'.format(SPACE * 2))
    for part in ui_path_parts:
        logging.debug('{}- {}'.format(SPACE * 3, part))

    for root, folders, files in os.walk(ui_path):
        logging.debug('{}root: {}'.format(SPACE * 3, root))

        parentMenu = rootMenu
        parent_path = ui_path

        rootname = os.path.basename(root)
        path_parts = os.path.split(root)
        logging.debug('{}path_parts:'.format(SPACE * 2))
        for part in path_parts:
            logging.debug('{}- {}'.format(SPACE * 3, part))

        if rootname != '.git':
            if rootname == 'ui':
                logging.debug(
                    "{}Root Menu detected: rootname is 'ui'.".format(
                        SPACE * 4))

            else:
                # get current root path parts
                root_path_parts = root.split(os.path.sep)
                logging.debug('{}root_path_parts:'.format(SPACE * 4))
                for part in root_path_parts:
                    logging.debug('{}- {}'.format(SPACE * 5, part))
                    if part not in ui_path_parts:
                        parentMenu = '|'.join([parentMenu, part])
                        parent_path = os.path.join(ui_path, part)

            logging.debug('{}parentMenu: {}'.format(SPACE * 3, parentMenu))

            folders.sort()
            for folder in folders:
                logging.debug('{}folder: {}'.format(SPACE * 4, folder))

                # Check for folder exceptions ---------------------------------
                folder_exception_found = 0
                folder_exceptions = ['.git']
                for folder_exception in folder_exceptions:
                    if folder == folder_exception:
                        logging.debug(
                            '{}Found folder_exception: {}'.format(
                                SPACE * 6, folder))
                        folder_exception_found = 1

                if folder_exception_found:
                    logging.debug(
                        '{}Folder exception found. Ignoring folder: {}'
                        .format(SPACE * 5, folder))
                else:
                    logging.debug(
                        "{}objectTypeUI: {}".format(
                            SPACE * 5, pm.objectTypeUI(parentMenu)))

                    logging.debug(
                        "{}Creating menuItem '{}' with parent '{}' ..."
                        .format(SPACE * 5, folder, parentMenu))
                    folderMenuItem = pm.menuItem(
                        folder, label=folder, parent=parentMenu, sm=True,
                        to=True)
                    logging.debug(
                        '{}folderMenuItem: {}'.format(
                            SPACE * 5, folderMenuItem))

                    folder_path = os.path.join(parent_path, folder)

                    if folder_path not in sys.path:
                        logging.debug(
                            "{}Updating sys.path with '{}'...".format(
                                SPACE * 6, folder_path))
                        sys.path.append(folder_path)

            files.sort()
            for file in files:
                logging.debug('{}file: {}'.format(SPACE * 4, file))

                # Check for file exceptions -----------------------------------
                file_exception_found = 0
                file_exceptions = ['.gitignore', '__init__.py']
                for file_exception in file_exceptions:
                    if file == file_exception:
                        logging.debug(
                            '{}Found file_exception_found: {}'.format(
                                SPACE * 6, file))
                        file_exception_found = 1

                if file_exception_found:
                    logging.debug(
                        '{}File exception found. Ignoring file: {}'.format(
                            SPACE * 5, file))
                else:
                    base, ext = os.path.splitext(file)
                    logging.debug('{}base: {}'.format(SPACE * 5, base))
                    logging.debug('{}ext: {}'.format(SPACE * 5, ext))

                    ext_exceptions = ['.pyc', '.gitignore', '.git', '.md']
                    ext_exception_found = 0
                    for ext_exception in ext_exceptions:
                        if ext == ext_exception:
                            logging.debug(
                                '{}found ext_exception: {}'.format(
                                    SPACE * 7, ext_exception))
                            ext_exception_found = 1

                    if ext_exception_found:
                        logging.debug(
                            '{}Extention exception found. Ignoring file: {}'
                            .format(SPACE * 6, file))
                    else:
                        command = ';'.join(
                            [
                                'print "Importing module \'{}\'..."'.format(
                                    base),
                                'import {}'.format(base),
                                'reload({})'.format(base)
                            ]
                        )

                        logging.debug(
                            '{}command: {}'.format(SPACE * 6, command))

                        item_label = file[:-3]
                        logging.debug(
                            "{}objectTypeUI: {}".format(
                                SPACE * 6, pm.objectTypeUI(parentMenu)))
                        logging.debug(
                            '{}parentMenu: {}'.format(SPACE * 6, parentMenu))

                        file_menu_item = pm.menuItem(
                            file,
                            label=item_label,
                            parent=parentMenu,
                            sm=False,
                            command=command,
                        )
                        logging.debug(
                            '{}file_menu_item: {}'.format(
                                SPACE * 6, file_menu_item))
    # -------------------------------------------------------------------------
