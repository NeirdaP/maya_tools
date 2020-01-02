"""Shapes Module."""
import re
import logging
import maya.cmds
import maya.mel
from . import lib, name


SPACE = ' ' * 4


def get_shapes(item):
    """Get item's shapes."""
    shapes = maya.cmds.listRelatives(item, c=True, s=True, fullPath=True)
    return shapes


def get_ghost_shapes(item):
    """Get Ghost Shapes."""
    shapes = maya.cmds.listRelatives(item, c=True, s=True, fullPath=True)
    if maya.cmds.objectType(item) in lib.DEFORMABLE_TYPES:
        shapes = [item]
    logging.info('shapes: {}'.format(shapes))

    ghost_shapes = []
    for shape in shapes:
        logging.info(
            '{}- {}'.format(SPACE, shape))
        connections = maya.cmds.listConnections(shape)
        if connections:
            logging.info(
                '{}connections ({}): {}'
                .format(SPACE * 2, len(connections), connections))
            real_connections = []
            for connection in connections:
                if maya.cmds.objectType(connection) != 'hyperLayout':
                    real_connections.append(connection)
            logging.info(
                '{}real_connections ({}): {}'
                .format(SPACE * 2, len(real_connections), real_connections))
            if not real_connections:
                ghost_shapes.append(shape)
        else:
            ghost_shapes.append(shape)
    if ghost_shapes:
        logging.info('ghost_shapes:')
        for ghost_shape in ghost_shapes:
            logging.info('{}- {}'.format(SPACE, ghost_shape))
    else:
        logging.info('No ghost_shape found.')
    return ghost_shapes


def get_deformable_items():
    """Get Deformable Items."""
    deformable_items = []
    items = maya.cmds.ls(type=lib.DEFORMABLE_TYPES)
    for item in items:
        transforms = maya.cmds.listRelatives(item, parent=True)
        if len(transforms) != 1:
            raise IndexError('Unexpected amount of transforms')
        transform = transforms[0]
        if transform not in deformable_items:
            deformable_items.append(transform)
    if not deformable_items:
        logging.info('No deformable item in the scene.')
    return deformable_items


def get_items_ghost_shapes(items=[]):
    """Get Items Ghost Shapes."""
    items_ghost_shapes = []
    if not items:
        logging.info(
            'No item provided, using the entire scene ({} items)...'
            .format(items))
        items = get_deformable_items()
    if items:
        for item in items:
            logging.info('item: {}'.format(item))
            ghost_shapes = get_ghost_shapes(item)
            if ghost_shapes:
                items_ghost_shapes.extend(ghost_shapes)
    return items_ghost_shapes


def delete_items_ghost_shapes(items=[]):
    """Delete Item Ghost Shapes."""
    ghost_shapes = get_items_ghost_shapes(items=items)
    amount = 0
    if ghost_shapes:
        amount = len(ghost_shapes)
        plural = 's' * (amount > 1)
        logging.info('Deleting {} ghost shape{}...'.format(amount, plural))
        for shape in ghost_shapes:
            logging.info('{}- {}'.format(SPACE, shape))
            maya.cmds.delete(shape)
        logging.info(
            'Successfully deleted {} ghost shape{}.'.format(amount, plural))
    return amount

def get_ring_centers(c=True, j=True):
    """Get Ring Centers."""
    points = 'curve -d 1 '
    sel = maya.cmds.ls(os=True, fl=True)
    ob = maya.cmds.ls(o=True, sl=True)
    num = []
    out = []
    edges = []
    joints = []
    for one in sel:
        strip = re.search(r"\[([0-9]+)\]", one)
        num.append(strip.group(1))
    size = len(num)
    if (size):
        if size == 1:
            edges = maya.cmds.polySelect(edgeRing=(int(num[0])), ns=True)
        if size == 2:
            edges = maya.cmds.polySelect(
                edgeRingPath=(int(num[0]), int(num[1])), ns=True)
        if size > 2:
            edges = num
        for one in edges:
            maya.cmds.select(ob)
            maya.cmds.polySelect(elb=int(one))
            clust = maya.cmds.cluster(n='poo#')
            maya.cmds.select(clear=True)
            posi = maya.cmds.getAttr(clust[0]+'HandleShape.origin')
            position = (posi[0][0], posi[0][1], posi[0][2])
            logging.info('position: {}'.format(position))
            if c:
                points += ('-p {} {} {} '.format(*position))
            if j:
                joints.append(maya.cmds.joint(p=position))
            # maya.cmds.delete(clust[0])
        if c:
            logging.info('points: {}'.format(points))
            out.append(maya.mel.eval(points))
        if j:
            for i in reversed(range(1, len(edges))):
                maya.cmds.parent(joints[i], joints[i-1])
            maya.cmds.joint(
                joints[0], e=True, oj = 'xyz', sao= 'zup', ch=True, zso=True)
            maya.cmds.joint(joints[-1],e=True, o =(0,0,0))
            out.append(joints[0])
        maya.cmds.select(out)
    else:
        print "Nothing is selected"
    return points



def add_locator_shape(item):
    """Add a locator shape to the given item (should be a transform)."""
    logging.debug("Adding locator shape to item {}...".format(item))
    previous_shapes = maya.cmds.listRelatives(item, hsapes=True)
    locator = maya.cmds.spaceLocator()

    locator_shape = maya.cmds.listRelatives(locator, shapes=True)
    new_name = '{}_loc_shape'.format(item)
    locator_shape = maya.cmds.rename(locator_shape, new_name)
    logging.debug('locator_shape: {}'.format(locator_shape))
    maya.cmds.parent(locator_shape, item, r=True, s=True)

    # Delete locator transform
    maya.cmds.delete(locator)
    return True


def add_locator_shape_to_items(items=None):
    """If no items are provided, then the current selection will be used."""
    if not items:
        items = maya.cmds.ls(sl=True)
    maya.cmds.undoInfo(openChunk=True)
    try:
        for item in items:
            add_locator_shape(item)
        maya.cmds.select(items, replace=True)
    finally:
        maya.cmds.undoInfo(closeChunk=True)
    return True


def get_geometry_nearest_uv(input_geometry, item_ref_position):
    """Get geometry nearest UV."""
    # Get input_surface's shape (taking only shape 0, ignoring every other
    # potential shape)
    if maya.cmds.objectType(input_geometry) == 'transform':
        input_shape = maya.cmds.listRelatives(input_geometry, shapes=True)[0]
    else:
        input_shape = input_geometry
    shape_type = maya.cmds.objectType(input_shape)
    logging.info('shape_type: {}'.format(shape_type))

    # Create a closestPointOn'Geometry' node
    node_name = {
        'nurbsSurface': (
            'closestPointOnSurface', 'worldSpace[0]', 'inputSurface'),
        'loft': ('closestPointOnSurface', 'outputSurface', 'inputSurface'),
        'mesh': ('closestPointOnMesh', 'worldMesh[0]', 'inMesh')}
    node_type, output_attr_name, input_attr_name = node_name.get(shape_type)
    closest_point_node = maya.cmds.createNode(
        node_type, name='_'.join([input_shape, node_type]))
    shape_output_attr = '.'.join([input_shape, output_attr_name])
    input_geo_attr = '.'.join([closest_point_node, input_attr_name])

    # Connect input_position into closestPointOnSurface node inPosition attr
    input_world_position = maya.cmds.xform(
        item_ref_position, query=True, ws=True, t=True)
    logging.info('input_world_position: {}'.format(input_world_position))
    maya.cmds.setAttr(
        '{}.inPosition'.format(closest_point_node), input_world_position[0],
        input_world_position[1], input_world_position[2])

    # Connect input_surface into closestPointOnSurface node inputSurface attr
    maya.cmds.connectAttr(shape_output_attr, input_geo_attr, force=True)

    # Get The UV Values
    output_u = maya.cmds.getAttr('{}.parameterU'.format(closest_point_node))
    output_v = maya.cmds.getAttr('{}.parameterV'.format(closest_point_node))
    output = (output_u, output_v)

    # Delete the closestPointOnSurface node
    maya.cmds.select(clear=True)
    maya.cmds.delete(closest_point_node)

    # Return the output UV values
    logging.info('UV output: {}'.format(output))
    return output


def set_smooth_level(shape, smooth_level):
    """Set smooth level."""
    sub_shapes = maya.cmds.ls(shape, sn=True)
    for sub_shape in sub_shapes:
        if maya.cmds.objExists(sub_shape):
            if smooth_level > 3:
                logging.debug(
                    "{}Warning: Smooth level is too high, clamping to 3"
                    .format(SPACE * 4))
                smooth_level = 3

            logging.debug("{}sub_shape: '{}'".format(SPACE * 3, sub_shape))
            logging.debug("{}smooth_level: {}".format(SPACE * 3, smooth_level))

            maya.cmds.setAttr('{}.smoothLevel'.format(sub_shape, smooth_level))
            # cmds.setAttr(sub_shape+'.useSmoothPreviewForRender', 0)


def optimize_smooth(items):
    """Optimize smooth."""
    if items:
        for item in items:
            shapes = []
            if maya.cmds.objectType(item) == "transform":
                logging.debug(
                    "{}Getting '{}' 's shapes...".format(SPACE * 4, item))
                shapes = maya.cmds.listRelatives(item, c=True, s=True)
            else:
                shapes = items

            logging.debug("shapes: ".format(SPACE * 3))
            for shape in shapes:
                logging.debug('{}- {}'.format(SPACE * 4, shape))

            if shapes:
                for shape in shapes:
                    if maya.cmds.objectType(shape) == "mesh":
                        logging.debug(
                            "{}optimizing shape '{}'..."
                            .format(SPACE * 6, shape))
                        set_smooth_level(shape, 1)
    else:
        logging.debug('{}No item given.'.format(SPACE * 6))


def get_shape_atomic_components(shape):
    """Get Shape Atomic Componnet."""
    shapes_dict = {
        'mesh': 'vtx[*]',
        'lattice': 'pt[*][*][*]',
        'nurbsCurve': 'cv[*]',
        'nurbsSurface': 'cv[*][*]'
    }
    if not name.check_homonyms(shape):
        return []

    shape_type = maya.cmds.objectType(shape)
    logging.debug('shape_type: {}'.format(shape_type))
    if shape_type not in shapes_dict:
        logging.warning("Unrecognized shape_type: '{}'".format(shape_type))
        return []
    component_name = shapes_dict.get(shape_type)
    logging.debug('component_name: {}'.format(component_name))
    if not component_name:
        logging.info(
            '{}Warning: No component_name could be found'.format(SPACE))
        return []

    pattern = '{}.{}'.format(shape, component_name)
    logging.debug('pattern: {}'.format(pattern))

    atomic_components = maya.cmds.ls(pattern, fl=True)
    logging.debug('atomic_components: {}'.format(atomic_components))
    return atomic_components


def get_atomic_components(items):
    """
    Get Atomic Components.

    returns a list of atomic components:
        - vertices (mesh),
        - lattice points (lattice),
        - control vert (nurbs)
    from selected items (which can be components or objects)
    """
    # Convert Items into vertices
    stored_selection = maya.cmds.ls(sl=True)

    atomic_components = []
    for item in items:
        logging.debug('item: {}'.format(item))
        if '.' in item:
            maya.cmds.select(item, replace=True)
            if '.e' in item or '.f' in item:
                maya.mel.eval('ConvertSelectionToVertices;')
            atomic_components.extend(maya.cmds.ls(sl=True, fl=True))
            maya.cmds.select(clear=True)
        else:
            object_type = maya.cmds.objectType(item)
            logging.debug('object_type: {}'.format(object_type))
            if object_type in ('transform', 'joint'):
                shapes = maya.cmds.listRelatives(
                    item, shapes=True, fullPath=True)
                for shape in shapes:
                    if maya.cmds.objectType(shape) == 'locator':
                        atomic_components.append(item)
                    else:
                        atomic_components.extend(
                            get_shape_atomic_components(shape))
            else:
                atomic_components.extend(get_shape_atomic_components(item))

    logging.debug('atomic_components ({}):'.format(len(atomic_components)))
    for component in atomic_components:
        logging.debug('{}- {}'.format(SPACE, component))

    # Remove duplicates
    atomic_components_set = set(atomic_components)
    atomic_components_list = list(atomic_components_set)

    maya.cmds.select(stored_selection, replace=True)

    return atomic_components_list


def rotate_shapes(item, rotation=(0, 0, 0)):
    """Rotate Shapes."""
    components = get_atomic_components([item])
    maya.cmds.xform(components, rotation=rotation)


def scale_shapes(item, scale=(1, 1, 1)):
    """Scale Shapes."""
    if not maya.cmds.objExists(item):
        raise RuntimeError("Given item {} doesn't exist".format(item))
    components = get_atomic_components([item])
    maya.cmds.select(clear=True)
    maya.cmds.scale(scale[0], scale[1], scale[2], components)
