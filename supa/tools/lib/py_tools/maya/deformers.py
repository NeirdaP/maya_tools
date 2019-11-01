import logging
import maya.cmds
import maya.mel

SPACE = ' ' * 4
LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.DEBUG)


def add_wave_deformer(geometries, name=None, controller=None, remove_list=[]):
    return add_nonLinear(
        geometries, deformer_type='wave', name=name, controller=controller,
        remove_list=remove_list)


def get_related_deformer(item='', deformer_type=''):
    '''
    Returns every deformer affecting given item
    (or every deformer of the specified type)
    '''
    logger = logging.getLogger('get_related_deformer')
    logger.setLevel(logging.DEBUG)

    intermediate_type = 'objectSet'

    if maya.cmds.objExists(item) == 0:
        maya.cmds.headsUpMessage(
            "Error: Give, item doesn't exist. Can only find a deformer from a "
            "given item.")

    logger.debug(
        '{}Looking for item {}" shapes (no intermediate)...'
        .format(SPACE, item))
    shapes = maya.cmds.listRelatives(item, shapes=True, ni=True)

    if not shapes:
        logger.debug('No shape found on item {}"'.format(SPACE * 2, item))
        return

    logger.debug('{}shapes: {}'.format(SPACE, shapes))

    searched_items = []
    for shape in shapes:
        logger.debug(
            '{}Looking for connections of type "{}" on shape "{}"...'
            .format(SPACE * 2, intermediate_type, shape))
        connections = maya.cmds.listConnections(
            shape, s=True, t=intermediate_type)
        if not connections:
            logger.debug(
                '{}No connection found on shape {}"'.format(SPACE * 4, shape))
            return
        logger.debug('{}connections: {}'.format(SPACE * 2, connections))

        logger.debug(
            '{}\nLooking for sub_connections of type {}" on each connection...'
            .format(SPACE, deformer_type))

        for connection in connections:
            logger.debug(
                '{}connection: "{}"...'.format(SPACE * 3, connection))
            sub_connections = maya.cmds.listConnections(
                connection, s=True, t=deformer_type)
            if not sub_connections:
                logger.debug(
                    '{}No sub_connections found on connection "{}"'
                    .format(SPACE * 4, connection))
            else:
                logger.debug(
                    '{}Found sub_connection(s) of type "{}".'
                    .format(SPACE * 4, deformer_type))
                for sub_connection in sub_connections:
                    logger.debug(
                        'sub_connection: {}'.format(SPACE * 5, sub_connection))
                    if sub_connection not in searched_items:
                        searched_items.append(sub_connection)

    logger.debug('{}searched_items: {}'.format(SPACE, searched_items))
    return searched_items


def add_wrap(deformed_geo, name='new_wrap#'):
    # Create Wrap deformer
    wrap = maya.cmds.deformer(deformed_geo, type='wrap', name=name)[0]

    maya.cmds.connectAttr(
        'shirt_msh2Shape.worldMatrix[0]', '{}.geomMatrix'.format(wrap))
    maya.cmds.connectAttr(
        'cloth_wrap_geo.dropoff', '{}.dropoff[0]'.format(wrap))
    maya.cmds.connectAttr(
        'cloth_wrap_geoBaseShape.worldMesh[0]',
        '{}.basePoints[0]'.format(wrap))
    maya.cmds.connectAttr(
        'cloth_wrap_geo.inflType', '{}.inflType[0]'.format(wrap))
    maya.cmds.connectAttr(
        'cloth_wrap_geo.smoothness', '{}.smoothness[0]'.format(wrap))
    maya.cmds.connectAttr(
        'cloth_wrap_geoShape.worldMesh[0]', '{}.driverPoints[0]'.format(wrap))

    return wrap


def disable_deformers(item, exclude_types=[]):
    SPACE = ' ' * 4
    history_entries = maya.cmds.listHistory(item)
    if not history_entries:
        LOGGER.error("item '{}' has no history entries.".format(item))
        return False
    LOGGER.info("item '{}' has {} entries.".format(item, len(history_entries)))
    for entry in history_entries:
        envelope_attr = '{}.envelope'.format(entry)
        if maya.cmds.objExists(envelope_attr):
            LOGGER.info(
                '{}{} ({}) has an enveloppe attribute ({})!'
                .format(
                    SPACE, entry, maya.cmds.objectType(entry), envelope_attr
                )
            )
            maya.cmds.setAttr(envelope_attr, 0)
    return True


def force_eval():
    """Force Maya to Reevaluate SkinClusters deformation by settings all the scene skinCluster's enveloppe to 0 and then back to 1."""
    skinClusters = maya.cmds.ls(type='skinCluster')
    if not skinClusters:

        return 0
    total_amount = len(skinClusters)
    maya.cmds.headsUpMessage(
        'Reevaluating {} skinClusters...'.format(total_amount))
    count = 0
    for node in skinClusters:
        envelope_attr = '{}.envelope'.format(node)
        current_value = maya.cmds.getAttr(envelope_attr)
        if current_value:
            for value in (0, current_value):
                maya.cmds.setAttr(envelope_attr, value)
            count += 1
    maya.cmds.headsUpMessage(
        'Reevaluated {}/{} skinClusters.'.format(count, total_amount))
    return count