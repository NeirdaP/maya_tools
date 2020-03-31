import logging
import maya.cmds

SPACE = ' ' * 4


def get_blendshapes_nodes_from_item(item):
    """Return a list of blendshape nodes affecting given item."""
    logging.debug("Getting blendshape nodes from item '{}'...".format(item))

    # Get Shapes
    shapes = maya.cmds.listRelatives(item, shapes=True, fullPath=True)
    if not shapes:
        logging.error("Given item has no shape")
        return []
    logging.debug('shapes {}'.format(len(shapes)))

    # Get Connections
    connections = []
    for shape in shapes:
        shape_connections = maya.cmds.listConnections(shape)
        if shape_connections:
            connections.extend(shape_connections)

    if not connections:
        logging.error("Given item has no connections")
        return []
    else:
        logging.debug('connections {}'.format(len(connections)))
        for connection in connections:
            logging.debug('{}- {}'.format(SPACE, connection))

        object_sets = set(maya.cmds.ls(connections, type='objectSet'))
        if not object_sets:
            logging.error("Given item belongs to no object_set")
            return []
        logging.debug('object_sets {}'.format(len(object_sets)))
        set_connections = []
        for object_set in object_sets:
            logging.debug('{}- {}'.format(SPACE, object_set))
            set_connections.extend(maya.cmds.listConnections(object_set))

        bs_nodes = []
        bcs_nodes = []
        if set_connections:
            bs_nodes = maya.cmds.ls(set_connections, type='blendShape')
            try:
                bcs_nodes = maya.cmds.ls(set_connections, type='DPK_bcs')
            except Exception as e:
                print e

        if bs_nodes:
            logging.debug('Found {} bs_nodes'.format(len(bs_nodes)))
            for bs_node in bs_nodes:
                logging.debug('{}- {}'.format(SPACE, bs_node))

        if bcs_nodes:
            logging.debug('Found {} bcs_nodes'.format(len(bcs_nodes)))
            for bcs_node in bcs_nodes:
                logging.debug('{}- {}'.format(SPACE, bcs_node))
        return bs_nodes + bcs_nodes


def create_corrective_blendshape(geometry, driver_attribute):
    """Create Corrective blendshape."""
    logging.debug('geometry: {}'.format(geometry))
    logging.debug('driver_attribute: {}'.format(driver_attribute))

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
    """Add Corrective blendshape."""
    logging.debug('geometry: {}'.format(geometry))
    logging.debug('driver_attribute: {}'.format(driver_attribute))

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


def get_input_blendshapes_from_node(blendshape_node=''):
    """
    Return a list containing the input targets of a given blendshape node.
    """
    blendshape_node_inputTarget_attribute = '{}.inputTarget'.format(
        blendshape_node)
    input_targets = maya.cmds.listConnections(
        blendshape_node_inputTarget_attribute)
    return input_targets


def add_input_blendshape(
        items, frontOfChain=True, prefix='', topologyCheck=False):
    """
    Add last selected item as blendshape target of every other selected item.
    """

    if not items:
        message = (
            'Please provide at least two items (last being the input target '
            'and others the object to deform)')
        return logging.error(message)

    deform_items = list(items[:-1])
    input_target = items[-1]

    for item in deform_items:
        item_short_name = item.split('|')[-1]
        bs_node_name = '{}{}_bsNode'.format(prefix, item_short_name)
        logging.debug('bs_node_name: {}'.format(bs_node_name))
        if maya.cmds.objExists(bs_node_name):
            message = 'Name {} already exists'.format(bs_node_name)
            logging.warning(message)
            bs_node = bs_node_name
            targets = maya.cmds.blendShape(bs_node, q=True, target=True)
            maya.cmds.blendShape(
                bs_node,
                e=True,
                t=(item, 1, input_target, 1.0))
        else:
            # raise NameError(message)
            maya.cmds.select(clear=True)
            bs_node = maya.cmds.blendShape(
                input_target, item, frontOfChain=frontOfChain,
                topologyCheck=topologyCheck, name=bs_node_name)[0]
            targets = maya.cmds.blendShape(bs_node, q=True, target=True)
        for target in targets:
            target = target.split(':')[-1]
            logging.debug('{}bs_node: {}'.format(SPACE, bs_node))
            logging.debug('{}traget: {}'.format(SPACE, target))
            bs = '.'.join((bs_node, target))
            logging.debug('Setting bs {} value to 1...'.format(bs))
            maya.cmds.setAttr(bs, 1)


def get_blendshapes_name_from_node(bs_node):
    if not maya.cmds.objectType(bs_node) in ('blendShape', 'DPK_bcs'):
        logging.error(
            'given bs_node is not of type blendShape ({})'
            .format(maya.cmds.objectType(bs_node)))
        return []
    return maya.cmds.listAttr("{}.weight".format(bs_node), m=True)


def get_item_blendshapes(item):
    bs_nodes = get_blendshapes_nodes_from_item(item)
    blendshapes = []
    for bs_node in bs_nodes:
        blendshapes += get_blendshapes_name_from_node(bs_node)
    return blendshapes
