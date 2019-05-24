import os
import sys
import logging
import pymel.core as pm


SPACE = ' ' * 4


def check_module(module_name=''):
    module = module_name
    if module in sys.modules:
        print "Module '{}' had already been imported".format(module_name)
        return 1
    else:
        print "Module '{}' had not been imported yet".format(module_name)
        return 0


def get_maya_main_window():
    '''
    Get Maya Main Window Name
    Name of the global variable for the Maya window
    '''
    logger = logging.getLogger('get_maya_main_window')
    logger.setLevel(logging.DEBUG)

    logger.debug('Detecting Main Maya window...')

    MainMayaWindow = pm.language.melGlobals['gMainWindow']

    logger.debug('MainMayaWindow: {}'.format(MainMayaWindow))

    return MainMayaWindow


def create_menu(folder, callbacks=[]):
    logger = logging.getLogger('create_menu')
    logger.setLevel(logging.DEBUG)

    ui_path = os.path.join(os.path.dirname(__file__), folder)
    logger.debug('{}ui_path: {}'.format(SPACE, ui_path))

    name_parts = folder.split('_')
    nice_name = '_'.join([n.capitalize() for n in name_parts])
    logger.debug('{}nice_name: {}'.format(SPACE, nice_name))

    name = nice_name

    if not os.path.exists(ui_path):
        raise RuntimeError("Given path doesn't exist.")

    # -------------------------------------------------------------------------
    logger.debug('{}Creating menu {}...'.format(SPACE, name))

    # Create supa.tools.lib.py_tools_menu--------------------------------------
    logger.debug(
        "{}Looking for existing menu nammed '{}'...".format(SPACE, name))
    icon_path = os.path.join(
        'L', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', '_sab_data',
        '_config', 'anim_datum_default.png', )
    if pm.menu(name, q=True, exists=True):
        logger.debug(
            "{}A menu nammed '{}' already exists. Deleting it...".format(
                SPACE * 2, name))
        pm.menu(name, e=True, dai=True)
        pm.deleteUI(name, menu=True)
        logger.debug('{}name deleted'.format(SPACE * 2))
    logger.debug("{}reating name...".format(SPACE))

    # Build a menu and parent under the Maya Window
    name = pm.menu(
        name, parent=get_maya_main_window(), to=True, familyImage=icon_path)
    logger.debug("{}Created: '{}'".format(SPACE, name))

    logger.debug('{}ui_path: {}'.format(SPACE, ui_path))
    # -------------------------------------------------------------------------

    # Read path to get content of supa.tools.lib.py_tools_menu ----------------
    # Reading path directory --------------------------------------------------
    logger.debug("{}Reading ui_path: '{}'...".format(SPACE, ui_path))
    rootMenu = name

    # get menu path parts
    ui_path_parts = ui_path.split(os.path.sep)
    logger.debug('{}ui_path_parts:'.format(SPACE * 2))
    for part in ui_path_parts:
        logger.debug('{}- {}'.format(SPACE * 2, part))
    for root, folders, files in os.walk(ui_path):
        logger.debug('{}root: {}'.format(SPACE * 3, root))

        parentMenu = rootMenu
        parent_path = ui_path

        rootname = os.path.basename(root)
        path_parts = os.path.split(root)
        logger.debug('{}path_parts:'.format(SPACE * 2))
        for part in path_parts:
            logger.debug('{}- {}'.format(SPACE * 3, part))

        if rootname != '.git':
            if rootname == 'ui':
                logger.debug(
                    "{}Root Menu detected: rootname is 'ui'.".format(
                        SPACE * 4))

            else:
                # get current root path parts
                root_path_parts = root.split(os.path.sep)
                logger.debug('{}root_path_parts:'.format(SPACE * 4))
                for part in root_path_parts:
                    logger.debug('{}- {}'.format(SPACE * 5, part))
                    if part not in ui_path_parts:
                        parentMenu = '{}{}|{}'.format(
                            SPACE * 6, parentMenu, part)
                        parent_path = os.path.join(ui_path, part)

            logger.debug('{}parentMenu: {}'.format(SPACE * 3, parentMenu))

            folders.sort()
            for folder in folders:
                logger.debug('{}folder: {}'.format(SPACE * 4, folder))

                # Check for folder exceptions ---------------------------------
                folder_exception_found = 0
                folder_exceptions = ['.git']
                for folder_exception in folder_exceptions:
                    if folder == folder_exception:
                        logger.debug(
                            '{}Found folder_exception: {}'.format(
                                SPACE * 6, folder))
                        folder_exception_found = 1

                if folder_exception_found:
                    logger.debug(
                        '{}Folder exception found. Ignoring folder: {}'
                        .format(SPACE * 5, folder))
                else:
                    logger.debug(
                        "{}objectTypeUI: {}".format(
                            SPACE * 5, pm.objectTypeUI(parentMenu)))

                    logger.debug(
                        "{}Creating menuItem '{}' with parent '{}' ..."
                        .format(SPACE * 5, folder, parentMenu))
                    folderMenuItem = pm.menuItem(
                        folder, label=folder, parent=parentMenu, sm=True,
                        to=True)
                    logger.debug(
                        '{}folderMenuItem: {}'.format(
                            SPACE * 5, folderMenuItem))

                    folder_path = os.path.join(parent_path, folder)

                    if folder_path not in sys.path:
                        logger.debug(
                            "{}Updating sys.path with '{}'...".format(
                                SPACE * 6, folder_path))
                        sys.path.append(folder_path)

            files.sort()
            for file in files:
                logger.debug('{}file: {}'.format(SPACE * 4, file))

                # Check for file exceptions -----------------------------------
                file_exception_found = 0
                file_exceptions = ['.gitignore', '__init__.py']
                for file_exception in file_exceptions:
                    if file == file_exception:
                        logger.debug(
                            '{}Found file_exception_found: {}'.format(
                                SPACE * 6, file))
                        file_exception_found = 1

                if file_exception_found:
                    logger.debug(
                        '{}File exception found. Ignoring file: {}'.format(
                            SPACE * 5, file))
                else:
                    base, ext = os.path.splitext(file)
                    logger.debug('{}base: {}'.format(SPACE * 5, base))
                    logger.debug('{}ext: {}'.format(SPACE * 5, ext))

                    ext_exceptions = ['.pyc', '.gitignore', '.git', '.md']
                    ext_exception_found = 0
                    for ext_exception in ext_exceptions:
                        if ext == ext_exception:
                            logger.debug(
                                '{}found ext_exception: {}'.format(
                                    SPACE * 7, ext_exception))
                            ext_exception_found = 1

                    if ext_exception_found:
                        logger.debug(
                            '{}Extention exception found. Ignoring file: {}'
                            .format(SPACE * 6, file))
                    else:
                        print_command = (
                            'print "Importing module \'{}\'..."'.format(base))
                        import_module_command = ('import {}'.format(base))
                        reload_module_command = ('reload({})'.format(base))
                        # launch_module_command = '{}.{}()'.format(base, base)

                        commands = (
                            print_command,
                            import_module_command,
                            reload_module_command,
                        )

                        command = ';'.join(commands)

                        logger.debug(
                            '{}command: {}'.format(SPACE * 6, command))

                        item_label = file[:-3]
                        logger.debug(
                            "{}objectTypeUI: {}".format(
                                SPACE * 6, pm.objectTypeUI(parentMenu)))

                        file_menu_item = pm.menuItem(
                            file, label=item_label, parent=parentMenu,
                            sm=False, command=command, image=icon_path)

                        logger.debug(
                            '{}file_menu_item: {}'.format(
                                SPACE * 6, file_menu_item))
    # -------------------------------------------------------------------------
