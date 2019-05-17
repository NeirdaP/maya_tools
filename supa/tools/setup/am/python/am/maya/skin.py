import logging
import maya.cmds
from supa_python.maya import shapes as maya_shapes

reload(maya_shapes)


SPACE = ' ' * 4


def get_relatedSkinClusters(source_input, seeked_deformer_type='skinCluster'):
    '''
    Get skinCluster from a geometry transform
    '''
    logger = logging.getLogger('get_relatedSkinClusters')
    logger.setLevel(logging.INFO)

    if maya.cmds.objExists(source_input) == 0:
        message = (
            "source_input '{}{}' doesn't exist".format(SPACE, source_input))
        logger.error(message)
        raise RuntimeError(message)

    logger.debug('source_input: {}'.format(source_input))

    # Get Shapes --------------------------------------------------------------
    logger.debug("{}Identifying source_geo from source_input...".format(SPACE))
    source_geo = ''
    name_parts = source_input.split('.')
    if len(name_parts) > 1:
        source_geo = str(name_parts[0])
    else:
        source_geo = str(source_input)
    logger.debug("{}source_geo: {}".format(SPACE * 2, source_geo))

    logger.debug("{}Identifying object_type...".format(SPACE))
    object_type = maya.cmds.objectType(source_geo)

    logger.debug("{}Identifying shapes from source_input...".format(SPACE))
    shapes = []
    if object_type in maya_shapes.DEFORMABLE_TYPES:
        shapes.append([0])
    elif object_type == 'transform':
        logger.debug("{}Listing shapes...".format(SPACE))
        shapes = maya.cmds.listRelatives(
            source_geo, shapes=True, fullPath=True)
        if not shapes:
            message = (
                "Item '{}' has no shape!".format(source_geo))
            logger.error(message)
            raise RuntimeError(message)
    else:
        message = ("Unrecognized objectType '{}'".format(object_type))
        logger.error(message)
        raise TypeError(message)

    logger.debug("{}shapes:".format(SPACE))
    for shape in shapes:
        logger.debug("{}- {}".format(SPACE * 2, shape))
    # -------------------------------------------------------------------------

    # Searching for related skin Cluster --------------------------------------
    logger.debug(
        "{}Getting related skinCluster from each shape...".format(SPACE))

    skinClusters = []
    for shape in shapes:
        logger.debug("{}- shape: {}".format(SPACE * 2, shape))

        logger.debug("{}listing shape's connections...".format(SPACE * 3))

        connections = maya.cmds.listConnections(shape)
        if not connections:
            logger.debug("{}No connections.".format(SPACE * 4))
            continue

        logger.debug("{}connections:".format(SPACE * 4))
        for connection in connections:
            connectedObjectType = maya.cmds.objectType(connection)

            logger.debug(
                "{}- {} (type: {})"
                .format(SPACE * 5, connection, connectedObjectType))

            if connectedObjectType == 'objectSet':
                logger.debug(
                    "{}objectSet type detected! Listing sub_connections..."
                    .format(SPACE * 6))

                sub_connections = maya.cmds.listConnections(connection)
                if not sub_connections:
                    logger.debug("{}No sub_connections.".format(SPACE * 7))
                    continue

                logger.debug("{}sub_connections:".format(SPACE * 7))
                for sub_connection in sub_connections:
                    connectedSubObjectType = maya.cmds.objectType(
                        sub_connection)
                    logger.debug(
                        "{}- {} (type: {})"
                        .format(
                            SPACE * 8, sub_connection, connectedSubObjectType))
                    if connectedSubObjectType == seeked_deformer_type:
                        logger.debug(
                            "{}connectedSubObject of seeked_deformer_type ({})"
                            " detected!"
                            .format(SPACE * 8, seeked_deformer_type))
                        if sub_connection not in skinClusters:
                            logger.debug(
                                "{}Adding '{}' to the skinClusters list..."
                                .format(SPACE * 9, sub_connection))
                            skinClusters.append(sub_connection)
                        else:
                            logger.debug(
                                "{}connectedSubObjectType has already "
                                "been added to the skinClusters list."
                                .format(SPACE * 9, SPACE))
    return skinClusters


def get_single_influenced_items(items):
    logger = logging.getLogger('skin_to_constraint')
    logger.setLevel(logging.DEBUG)

    if not items:
        raise RuntimeError('No items given.')

    logger.debug('items:')
    not_skinned_items = []
    single_influenced_items = []
    for item in items:
        logger.debug('{}- {}'.format(SPACE, item))

        # listHistory
        history_inputs = maya.cmds.listHistory(item)
        item_skinned = False
        for history_input in history_inputs:
            if maya.cmds.objectType(history_input) == 'skinCluster':
                item_skinned = True

        if item_skinned:
            # get item skinCluster influences
            influences = maya.cmds.skinCluster(item, q=True, inf=True)

            if len(influences) == 1:
                logger.debug(
                    "{}item '{}' has only one influence".format(
                        SPACE * 2, item))
                single_influenced_items.append((item, influences[0]))
        else:
            not_skinned_items.append(item)

    # Print result
    logger.info(
        'Found {} items with single influence:'.format(
            len(single_influenced_items)))
    for item, influence in single_influenced_items:
        logger.info('{}- {}'.format(SPACE, item))

    if not_skinned_items:
        logger.info(
            'Found {} items without any skinCluster:'.format(
                len(not_skinned_items)))
        for item in not_skinned_items:
            logger.info('{}- {}'.format(SPACE, item))

    return single_influenced_items
