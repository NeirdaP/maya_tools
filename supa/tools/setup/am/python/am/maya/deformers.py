import logging
import maya.cmds
import maya.mel

SPACE = ' ' * 4
LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.DEBUG)


def add_nonLinear(
        geometries, deformer_type, name=None, controller=None, remove_list=[]):
    if deformer_type not in ('wave', 'bend', 'squash'):
        raise TypeError(
            "Deformer type '{}' is not valid.".format(deformer_type))

    # Create deformer
    deformer, handle = maya.cmds.nonLinear(
        geometries, type=deformer_type, name=name)

    connections = maya.cmds.listConnections('{}.message'.format(deformer))
    deformer_set = None
    for connected_node in connections:
        if maya.cmds.objectType(connected_node) == 'objectSet':
            deformer_set = str(connected_node)

    if name:
        deformer = maya.cmds.rename(deformer, name)
        handle = maya.cmds.rename(handle, '{}_handle'.format(name))
        deformer_set = maya.cmds.rename(deformer_set, '{}_set'.format(name))

    print(
        'Created deformer {} and handle {} and deformer {}'
        .format(deformer, handle, deformer_set))

    if controller:
        # Report Attributes on Controller
        maya.mel.eval('amSrc(amPath()+"librairies/amAttr_lib.mel");')
        remove_cmd = '{'
        if remove_list:
            for idx, item in enumerate(remove_list):
                print 'idx: {}, item: {}'.format(idx, item)
                if idx > 0:
                    remove_cmd += ', '
                    print 'remove_cmd: {}'.format(remove_cmd)
                remove_cmd += '"{}"'.format(item)
                print 'remove_cmd: {}'.format(remove_cmd)

        remove_cmd += '}'
        print 'remove_cmd: {}'.format(remove_cmd)
        mel_command = (
            'amReportDeformerAttrs("%s", "%s", %s);'
            % (deformer, controller, remove_cmd))
        print mel_command
        maya.mel.eval(mel_command)
    return handle


def add_wave_deformer(geometries, name=None, controller=None, remove_list=[]):
    return add_nonLinear(
        geometries, deformer_type='wave', name=name, controller=controller,
        remove_list=remove_list)


def get_related_deformer(item='', deformer_type=''):
    '''
    Returns every deformer affecting given item
    (or every deformer of the specified type)
    '''
    logger = logging.getLogger('|')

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
