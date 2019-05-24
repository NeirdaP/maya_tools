import maya.cmds
import logging
from supa.tools.lib.py_tools import supa_math

reload(supa_math)

SPACE = ' ' * 4
LOGGER = logging.getLogger('|')
LOGGER.setLevel(logging.INFO)


def get_distance_between_items(item_a, item_b):
    position_a = maya.cmds.xform(item_a, q=True, t=True, ws=True)
    position_b = maya.cmds.xform(item_b, q=True, t=True, ws=True)
    return supa_math.get_distance_between_positions(position_a, position_b)


def get_item_position(item):
    if len(maya.cmds.ls(item, fl=True)) != 1:
        raise RuntimeError('Pleave provide only a single item')
    return maya.cmds.xform(item, q=True, ws=True, t=True)


def get_pivots_center(items, create_loc=False):
    '''
    Returns given item pivots average position
    '''
    logger = logging.getLogger('get_pivots_center')
    logger.setLevel(logging.DEBUG)
    if not items:
        message = 'Please provide items'
        LOGGER.error(message)
        raise RuntimeError(message)

    positions = []
    for item in items:
        logger.debug('item: {}'.format(item))
        position = maya.cmds.xform(item, q=True, ws=True, t=True)
        positions.append(position)
    logger.debug('positions: {}'.format(positions))

    average_position = supa_math.get_coordinates_average(positions)
    logger.debug('average_position: {}'.format(average_position))
    if create_loc:
        locator = maya.cmds.spaceLocator(n='average_position_loc#')[0]
        maya.cmds.xform(locator, ws=True, t=average_position)
    return average_position


def get_pivots_size(items):
    '''
    '''
    logger = logging.getLogger('get_pivots_size')
    logger.setLevel(logging.INFO)

    higher_distance = 0.0
    for item_a, item_b in zip(items, reversed(items)):
        if item_a != item_b:
            logger.debug(
                "{}- item_a: '{}', item_b: '{}'".format(SPACE, item_a, item_b))
            distance = get_distance_between_items(item_a, item_b)
            logger.debug('{}distance: {}'.format(SPACE * 2, distance))

            if distance > higher_distance:
                higher_distance = distance

    logger.debug('{}higher_distance: {}'.format(SPACE, higher_distance))
    return higher_distance
