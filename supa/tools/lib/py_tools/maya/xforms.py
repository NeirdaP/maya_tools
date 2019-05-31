import maya.cmds
import logging
from supa.tools.lib.py_tools import supa_math
from . import lib

reload(supa_math)
reload(lib)

SPACE = ' ' * 4
LOGGER = logging.getLogger(':')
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

    logger.debug('items:')
    for item in items:
        logger.debug('{}- {}'.format(SPACE, item))

    flatten_items = maya.cmds.ls(items, flatten=True)
    positions = []
    logger.debug('flatten_items:')
    for item in flatten_items:
        logger.debug('{}- {}'.format(SPACE, item))
        position = maya.cmds.xform(item, q=True, ws=True, t=True)
        logger.debug('{}position: {}'.format(SPACE * 2, position))
        positions.append(position)
    logger.debug('positions:')
    for position in position:
        logger.debug('{}- {}'.format(SPACE, position))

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


def get_lookat_matrix(
        center,
        aim,
        up,
        aimVector=(1, 0, 0),
        upVector=(0, 1, 0)):
    # matrix = list(lib.IDENTITY)
    logger = logging.getLogger('get_lookat_matrix')
    logger.setLevel(logging.DEBUG)

    nodes = []
    if not aim:
        aim = [c + aimVector[i] for i, c in enumerate(center)]
    logger.debug('aim: {}'.format(aim))

    if not up:
        up = [c + upVector[i] for i, c in enumerate(center)]
    logger.debug('up: {}'.format(up))

    settings = (('center', center), ('aim', aim), ('up', up))
    for name, position in settings:
        node = maya.cmds.createNode(
            'transform', name='_'.join(['lookat', name, 'tmp']))
        shape = maya.cmds.createNode(
            'locator',
            parent=node,
            name='_'.join(['lookat', name, 'tmp', 'Shape']))
        logger.debug('{}name: {}'.format(SPACE, name))
        logger.debug('{}position: {}'.format(SPACE, position))
        maya.cmds.xform(node, ws=True, t=position)
        nodes.append(node)
    center_object, aim_object, up_object = nodes

    maya.cmds.aimConstraint(
        aim_object,
        center_object,
        aimVector=aimVector,
        upVector=upVector,
        worldUpType='object',
        worldUpObject=up_object)
    matrix = maya.cmds.xform(center_object, q=True, ws=True, matrix=True)

    maya.cmds.delete(nodes)

    return matrix
