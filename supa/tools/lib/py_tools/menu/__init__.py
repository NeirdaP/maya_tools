import os
import logging
import traceback

'''
Package that creates custom maya menus
'''

try:
    logger = logging.getLogger('__init__')
    logger.setLevel(logging.DEBUG)
    SPACE = ' ' * 4

    logger.debug('Initializing supa_menu...')

    # Import
    logger.debug('{}Importing supa_menu module...'.format(SPACE))
    from supa.tools.lib.py_tools.menu import supa_menu
    reload(supa_menu)

    # Define menu_root_path ---------------------------------------------------
    # local_menu_root_path = os.path.join(
    #     'E:', os.path.sep, 'system', 'profiles', 'simonreynaud.SUPAMONKS',
    #     '_scripts', 'suparig', 'supa.tools.lib.py_tools', 'menu')
    # network_menu_root_path = os.path.join(
    #     'L:', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB',
    #     'Simonk', 'supa.tools.lib.py_tools', 'menu')
    menu_root_path = os.path.dirname(__file__)

    logger.debug('{}menu_root_path: {}'.format(SPACE, menu_root_path))

    if not os.path.isdir(menu_root_path):
        # menu_root_path = network_menu_root_path
        raise RuntimeError('Given menu_root_path does not exist.')

    if not os.path.isdir(menu_root_path):
        raise RuntimeError(
            "Given menu_root_path {} doesn't exist!".format(menu_root_path))
    # --------------------------------------------------------------------------

    for menu in ('smks_rigging', 'smks_anim'):
        logger.debug('{}Creating menu {}...'.format(SPACE, menu))

        menu_path = os.path.join(menu_root_path, menu)
        logger.debug('{}menu_path: {}'.format(SPACE * 2, menu_path))

        name_parts = menu.split('_')
        nice_name = '_'.join([n.capitalize() for n in name_parts])
        logger.debug('{}nice_name: {}'.format(SPACE * 3, nice_name))
        supa_menu.create_menu(name='_{}_'.format(nice_name), ui_path=menu_path)

except Exception:
    traceback.print_exc()
