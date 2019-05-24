import logging
import pprint
import traceback
import maya.cmds
from supa.tools.lib.py_tools.maya import shapes
from supa.tools.lib.py_tools.rigging import xforms

reload(shapes)
reload(xforms)

SPACE = ' ' * 4


def snap_items(items_to_snap=[], target_items=[]):
    logger = logging.getLogger('snap_items')
    logger.setLevel(logging.DEBUG)

    maya.cmds.undoInfo(openChunk=True)

    try:
        if not target_items or not items_to_snap:
            logger.error('Check inputs')
            return False

        logger.debug('items_to_snap:')
        for item in items_to_snap:
            logger.debug('{}- {}'.format(SPACE, item))

        logger.debug('target_items:')
        for item in target_items:
            logger.debug('{}- {}'.format(SPACE, item))

        # Get target settings
        settings = {'ws': True}
        targets = []
        if len(target_items) == 1 and \
                maya.cmds.objectType(target_items[0]) in (
                    'transform', 'joint', 'locator'):
            settings['matrix'] = maya.cmds.xform(
                target_items, q=True, ws=True, matrix=True)
            targets = list(target_items)
        else:
            atomic_components = shapes.get_atomic_components(target_items)
            logger.debug(
                '{}atomic_components ({}):'.format(
                    SPACE, len(atomic_components)))
            for component in atomic_components:
                logger.debug('{}- {}'.format(SPACE, component))

            settings['translation'] = xforms.get_pivots_center(
                atomic_components)
            targets = list(atomic_components)

        logger.debug('settings:')
        pprint.pprint(settings)

        logger.debug('targets:')
        for target in targets:
            logger.debug('{}- {}'.format(SPACE, target))

        # Snap items
        for item in items_to_snap:
            logger.debug(
                '{}Snapping item {} at the center of {} targets...'.format(
                    SPACE, item, len(targets)))
            maya.cmds.xform(item, **settings)
    except Exception:
        traceback.print_exc()

    maya.cmds.undoInfo(closeChunk=True)
