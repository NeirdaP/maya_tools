import logging
import traceback

'''
Package that creates custom maya menus
'''

try:
    logger = logging.getLogger('menu.__init__')
    logger.setLevel(logging.DEBUG)
    SPACE = ' ' * 4

    logger.debug('Initializing menus...')

    # Import
    logger.debug('{}Importing menu modules...'.format(SPACE))
    from . import create
    # reload(create)

    # for folder in ('rig', 'anim'):
    #     logger.debug('{}Creating {} menu...'.format(SPACE, folder))
    #     create.create_menu(folder=folder)

except Exception:
    traceback.print_exc()
