import maya.cmds
import logging

SPACE = ' ' * 4
LOGGER = logging.getLogger('>>')
LOGGER.setLevel(logging.DEBUG)


def get_blendshapes_nodes_from_item(item):
    LOGGER.debug("Getting blendshape nodes from item '{}'...".format(item))

    # Get Shapes
    shapes = maya.cmds.listRelatives(item, shapes=True, fullPath=True)
    if not shapes:
        LOGGER.error("Given item has no shape")
        return []
    LOGGER.debug('shapes {}'.format(len(shapes)))

    # Get Connections
    connections = []
    for shape in shapes:
        shape_connections = maya.cmds.listConnections(shape)
        connections.extend(shape_connections)

    if not connections:
        LOGGER.error("Given item has no connections")
        return []
    else:
        LOGGER.debug('connections {}'.format(len(connections)))
        for connection in connections:
            LOGGER.debug('{}- {}'.format(SPACE, connection))

        object_sets = set(maya.cmds.ls(connections, type='objectSet'))
        if not object_sets:
            LOGGER.error("Given item belongs to no object_set")
            return []
        LOGGER.debug('object_sets {}'.format(len(object_sets)))
        set_connections = []
        for object_set in object_sets:
            LOGGER.debug('{}- {}'.format(SPACE, object_set))
            set_connections.extend(maya.cmds.listConnections(object_set))

        bs_nodes = []
        bcs_nodes = []
        if set_connections:
            bs_nodes = maya.cmds.ls(set_connections, type='blendShape')
            bcs_nodes = maya.cmds.ls(set_connections, type='DPK_bcs')

        LOGGER.debug('Found {} bs_nodes'.format(len(bs_nodes)))
        if bs_nodes:
            for bs_node in bs_nodes:
                LOGGER.debug('{}- {}'.format(SPACE, bs_node))

        LOGGER.debug('Found {} bcs_nodes'.format(len(bcs_nodes)))
        if bcs_nodes:
            for bcs_node in bcs_nodes:
                LOGGER.debug('{}- {}'.format(SPACE, bcs_node))
        return bs_nodes + bcs_nodes


def create_corrective_blendshape(geometry, driver_attribute):
    '''
    Create Corrective blendshape
    '''
    print ('\nGetting logging basic config...')
    basic_config = logging.basicConfig
    print ('basic_config instance: {}'.format(basic_config))

    print ('\nGetting logger...')
    logger = logging.getLogger('create_corrective_blendshape')
    print ('logger: {}'.format(logger))

    print ('\nSetting logger level...')
    logger.setLevel(logging.DEBUG)
    print (
        'logger level has been set to: {}'.format(logger.level))

    logger.debug('geometry: {}'.format(geometry))
    logger.debug('driver_attribute: {}'.format(driver_attribute))

    if not maya.cmds.objExists(geometry):
        raise NameError("Given geometry doesn't exist")

    if not maya.cmds.objExists(driver_attribute):
        raise NameError("Given driver_attribute doesn't exist")

    maya.cmds.undoInfo(openChunk=True)

    # Compute new names
    skinned_bs_name = '{}_{}_skin_bs'.format(geometry, driver_attribute)

    corrective_bs_geo_name = (
        '{}_{}_corrective_bs'.format(geometry, driver_attribute))

    tmp_pose_geo_name = '{}_{}_tmp_pose_geo'.format(geometry, driver_attribute)

    # Duplicate geometry
    duplicates = []
    for name in [skinned_bs_name, corrective_bs_geo_name, tmp_pose_geo_name]:
        new_duplicates = maya.cmds.duplicate(geometry, name=name)
        duplicates.append(new_duplicates[0])

    skinned_bs, corrective_bs_geo, tmp_pose_geo = duplicates

    maya.cmds.undoInfo(closeChunk=True)

    return tmp_pose_geo


def add_corrective_blendshape(geometry, corrective_bs_geo, driver_attribute):
    '''
    Add Corrective blendshape
    '''

    print ('\nGetting logging basic config...')
    basic_config = logging.basicConfig
    print ('basic_config instance: {}'.format(basic_config))

    print ('\nGetting logger...')
    logger = logging.getLogger('create_corrective_blendshape')
    print ('logger: {}'.format(logger))

    print ('\nSetting logger level...')
    logger.setLevel(logging.DEBUG)
    print (
        'logger level has been set to: {}'.format(logger.level))

    logger.debug('geometry: {}'.format(geometry))
    logger.debug('driver_attribute: {}'.format(driver_attribute))

    if not maya.cmds.objExists(geometry):
        raise NameError("Given geometry doesn't exist")

    if not maya.cmds.objExists(driver_attribute):
        raise NameError("Given driver_attribute doesn't exist")

    maya.cmds.undoInfo(openChunk=True)

    # Blendshape
    bs_node_name = '{}_bs_node'.format(geometry)

    # Get already existing blendshape node
    bs_node = ''

    if not bs_node:
        # Create blendshape node
        blendshapes = [corrective_bs_geo]
        base_shape = geometry
        bs_node = maya.cmds.blendShape(blendshapes, base_shape, n=bs_node_name)

    if not maya.cmds.objExists(bs_node):
        raise RuntimeError("bs_node doesn't exist")

    # Driven bs_node attribute
    driven_bs_attr = '{}.{}'.format(bs_node, corrective_bs_geo)

    # Create driven key
    default_value = maya.cmds.getAttr(driver_attribute)

    maya.cmds.setDrivenKeyframe(
        bs_node,
        attribute=driven_bs_attr,
        value=0.0,
        driverValue=0.0,
        currentDriver=driver_attribute)

    maya.cmds.setDrivenKeyframe(
        bs_node,
        attribute=driven_bs_attr,
        value=default_value,
        driverValue=1.0,
        currentDriver=driver_attribute)

    maya.cmds.undoInfo(closeChunk=True)

    return geometry, corrective_bs_geo


def get_input_blendshapes_from_node(blendShape_node=''):
    '''
    Returns a list containing the input targets of a given blendshape node
    '''
    blendShape_node_inputTarget_attribute = '{}.inputTarget'.format(
        blendShape_node)
    input_targets = maya.cmds.listConnections(
        blendShape_node_inputTarget_attribute)
    return input_targets


def add_input_blendshape(
        items, frontOfChain=True, prefix='', topologyCheck=False):
    '''
    items = ('c_extra_front_msh',)
    '''
    logger = logging.getLogger('|')
    logger.setLevel(logging.DEBUG)
    if not items:
        message = (
            'Please provide at least two items (last being the input target '
            'and others the object to deform)')
        return logger.error(message)

    deform_items = list(items[:-1])
    input_target = items[-1]

    for item in deform_items:
        bs_node_name = '{}{}_bsNode'.format(prefix, item)
        logger.debug('bs_node_name: {}'.format(bs_node_name))
        if maya.cmds.objExists(bs_node_name):
            raise NameError('Name {} already exists'.format(bs_node_name))
        bs_node = maya.cmds.blendShape(
            input_target, item, frontOfChain=frontOfChain,
            topologyCheck=topologyCheck, name=bs_node_name)[0]
        targets = maya.cmds.blendShape(bs_node, q=True, target=True)
        for target in targets:
            target = target.split(':')[-1]
            logger.debug('{}bs_node: {}'.format(SPACE, bs_node))
            logger.debug('{}traget: {}'.format(SPACE, target))
            bs = '.'.join((bs_node, target))
            logger.debug('Setting bs {} value to 1...'.format(bs))
            maya.cmds.setAttr(bs, 1)


def get_blendshapes_name_from_node(bs_node):
    if not maya.cmds.objectType(bs_node) in ('blendShape', 'DPK_bcs'):
        LOGGER.error(
            'given bs_node is not of type blendShape ({})'
            .format(maya.cmds.objectType(bs_node)))
        return []
    return maya.cmds.listAttr("{}.weight".format(bs_node), m=True)
