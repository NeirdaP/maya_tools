import os
import sys
import logging
import pymel.core as pm


def get_dir_name():
    dirname = os.path.dirname(os.path.realpath('__file__'))
    return dirname


def check_module(module_name=''):
    module = module_name
    if module in sys.modules:
        print "Module '{}' had already been imported".format(module_name)
        return 1
    else:
        print "Module '{}' had not been imported yet".format(module_name)
        return 0


# def update_sys_path(menu_path, ui_path):
#     logger = logging.getLogger('update_sys_path')
#     logger.setLevel(logging.DEBUG)
#     # Adding paths to sys.path-------------------------------------------------
#     for py_path in (menu_path, ui_path):
#         if py_path not in sys.path:
#             logger.debug("Updating sys.path with '{}'...".format(py_path))
#             sys.path.append(py_path)
#     # -------------------------------------------------------------------------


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


# def create_default_menu(name='default_menu'):
#     logger = logging.getLogger('create_default_menu')
#     logger.setLevel(logging.DEBUG)

#     logger.debug('Start...')

#     MainMayaWindow = get_maya_main_window()
#     # -------------------------------------------------------------------------

#     # Create supa.tools.lib.py_tools_menu--------------------------------------------------
#     logger.debug("Checking for existing '{}'...".format(name))

#     # Build a menu and parent under the Maya Window----------------------------
#     icon_path = os.path.join(
#         'L', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', '_sab_data',
#         '_config', 'anim_datum_default.png', )
#     if pm.menu(name, q=True, exists=True):
#         logger.debug(
#             "A menu nammed '{}' already exists. Deleting it...".format(name))
#         pm.menu(name, e=True, dai=True)
#         pm.deleteUI(name, menu=True)
#         logger.debug('name deleted')
#     logger.debug("Creating name...")

#     menu = pm.menu(
#         name, parent=MainMayaWindow, to=True, familyImage=icon_path)
#     logger.debug("Created: '{}'".format(name))

#     return menu


# def add_menu_items(
#         items_parent_menu, items_label, items_icon, items_callback=[]):
#     logger = logging.getLogger('add_menu_items')
#     logger.setLevel(logging.DEBUG)

#     logger.debug('items_parent_menu: {}'.format(items_parent_menu))
#     logger.debug('items_label: {}'.format(items_label))
#     logger.debug('items_icon: {}'.format(items_icon))
#     logger.debug('items_callback: {}'.format(items_callback))

#     menu_items = []
#     for label, icon in zip(items_label, items_icon):
#         logger.debug('Adding menu item {} ...'.format(items_label))
#         # menu_item = pm.menuItem(
#         #     label=label, parent=items_parent_menu,
#         #     sm=False, command=callback, image=icon)
#         menu_item = pm.menuItem(
#             label=label, image=icon, parent=items_parent_menu,
#             sm=False)
#         menu_items.append(menu_item)

#     return menu_items


# def default_menu():
#     logger = logging.getLogger('default_menu')
#     logger.setLevel(logging.DEBUG)

#     logger.debug('Creating default menu...')
#     menu = create_default_menu()
#     icon_path = os.path.join(
#         'L', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', '_sab_data',
#         '_config', 'anim_datum_default.png', )
#     items_label = ['first', 'second']
#     items_icon = [icon_path, icon_path]
#     items_callback = []
#     menu_items = add_menu_items(
#         menu, items_label, items_icon, items_callback)

#     logger.debug('menu_items {} ...'.format(menu_items))
#     return menu_items


def create_menu(name='_Supa_Menu_', callbacks=[], ui_path=''):
    if not os.path.exists(ui_path):
        print "Error: given path doesn't exist"
        return

    logger = logging.getLogger('create_menu')
    logger.setLevel(logging.INFO)
    logger.debug('Start...')

    MainMayaWindow = get_maya_main_window()
    # -------------------------------------------------------------------------

    # Create supa.tools.lib.py_tools_menu--------------------------------------------------
    logger.debug("Looking for existing menu nammed '{}'...".format(name))
    icon_path = os.path.join(
        'L', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', '_sab_data',
        '_config', 'anim_datum_default.png', )
    if pm.menu(name, q=True, exists=True):
        logger.debug(
            "A menu nammed '{}' already exists. Deleting it...".format(name))
        pm.menu(name, e=True, dai=True)
        pm.deleteUI(name, menu=True)
        logger.debug('name deleted')
    logger.debug("Creating name...")

    # Build a menu and parent under the Maya Window
    name = pm.menu(
        name, parent=MainMayaWindow, to=True, familyImage=icon_path)
    logger.debug("Created: '{}'".format(name))

    logger.debug('ui_path: {}'.format(ui_path))
    # -------------------------------------------------------------------------

    # Read path to get content of supa.tools.lib.py_tools_menu ----------------------------
    # Reading path directory --------------------------------------------------
    logger.debug("Reading ui_path: '{}'...".format(ui_path))
    rootMenu = name

    # get menu path parts
    ui_path_parts = ui_path.split(os.path.sep)
    logger.debug('ui_path_parts:')
    for part in ui_path_parts:
        logger.debug(part)
    for root, folders, files in os.walk(ui_path):
        logger.debug('root: {}'.format(root))

        parentMenu = rootMenu
        parent_path = ui_path

        rootname = os.path.basename(root)
        path_parts = os.path.split(root)
        logger.debug('path_parts: ')
        for part in path_parts:
            logger.debug(part)

        if rootname != '.git':
            if rootname == 'ui':
                logger.debug("Root Menu detected: rootname is 'ui'.")

            else:
                # get current root path parts
                root_path_parts = root.split(os.path.sep)
                logger.debug('root_path_parts:')
                for part in root_path_parts:
                    logger.debug(part)
                    if part not in ui_path_parts:
                        parentMenu = '{}|{}'.format(parentMenu, part)
                        parent_path = os.path.join(ui_path, part)

            logger.debug('parentMenu: {}'.format(parentMenu))

            folders.sort()
            for folder in folders:
                logger.debug('folder: {}'.format(folder))

                # Check for folder exceptions ---------------------------------
                folder_exception_found = 0
                folder_exceptions = ['.git']
                for folder_exception in folder_exceptions:
                    if folder == folder_exception:
                        logger.debug(
                            'Found folder_exception: {}'.format(folder))
                        folder_exception_found = 1

                if folder_exception_found:
                    logger.debug(
                        'Folder exception found. Ignoring folder: {}'
                        .format(folder))
                else:
                    logger.debug(
                        "objectTypeUI: {}"
                        .format(pm.objectTypeUI(parentMenu)))

                    logger.debug(
                        "Creating menuItem '{}' with parent '{}' ..."
                        .format(folder, parentMenu))
                    folderMenuItem = pm.menuItem(
                        folder, label=folder, parent=parentMenu, sm=True,
                        to=True)
                    logger.debug('folderMenuItem: ' + folderMenuItem)

                    folder_path = os.path.join(parent_path, folder)

                    if folder_path not in sys.path:
                        logger.debug(
                            "Updating sys.path with '{}'..."
                            .format(folder_path))
                        sys.path.append(folder_path)

            files.sort()
            for file in files:
                logger.debug('file: {}'.format(file))

                # Check for file exceptions -----------------------------------
                file_exception_found = 0
                file_exceptions = ['.gitignore', '__init__.py']
                for file_exception in file_exceptions:
                    if file == file_exception:
                        logger.debug(
                            'Found file_exception_found: {}'.format(file))
                        file_exception_found = 1

                if file_exception_found:
                    logger.debug(
                        'File exception found. Ignoring file: {}'
                        .format(file))
                else:
                    base, ext = os.path.splitext(file)
                    logger.debug('base: {}'.format(base))
                    logger.debug('ext: {}'.format(ext))

                    ext_exceptions = ['.pyc', '.gitignore', '.git', '.md']
                    ext_exception_found = 0
                    for ext_exception in ext_exceptions:
                        if ext == ext_exception:
                            logger.debug(
                                'found ext_exception: {}'
                                .format(ext_exception))
                            ext_exception_found = 1

                    if ext_exception_found:
                        logger.debug(
                            'Extention exception found. '
                            'Ignoring file: {}'.format(file))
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

                        logger.debug('command: {}'.format(command))

                        item_label = file[:-3]
                        logger.debug(
                            "objectTypeUI: {}"
                            .format(pm.objectTypeUI(parentMenu)))

                        file_menu_item = pm.menuItem(
                            file, label=item_label, parent=parentMenu,
                            sm=False, command=command, image=icon_path)

                        logger.debug(
                            'file_menu_item: {}'.format(file_menu_item))
    # -------------------------------------------------------------------------
