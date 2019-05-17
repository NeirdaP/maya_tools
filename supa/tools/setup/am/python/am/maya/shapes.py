import logging
import maya.cmds

SPACE = ' ' * 4
LOGGER = logging.getLogger('|')
LOGGER.setLevel(logging.INFO)

DEFORMABLE_TYPES = ['nurbsCurve', 'mesh', 'lattice']

SHAPE_TYPES = list(DEFORMABLE_TYPES)
SHAPE_TYPES.extend(('locator',))


def get_shapes(item):
    '''
    get item's shapes
    '''
    shapes = maya.cmds.listRelatives(item, c=True, s=True)
    return shapes


def get_ghost_shapes(item):
    shapes = maya.cmds.listRelatives(item, c=True, s=True, fullPath=True)
    if maya.cmds.objectType(item) in DEFORMABLE_TYPES:
        shapes = [item]
    LOGGER.info('shapes: {}'.format(shapes))

    ghost_shapes = []
    for shape in shapes:
        LOGGER.info(
            '{}- {}'.format(SPACE, shape))
        connections = maya.cmds.listConnections(shape)
        if connections:
            LOGGER.info(
                '{}connections ({}): {}'
                .format(SPACE * 2, len(connections), connections))
            real_connections = []
            for connection in connections:
                if maya.cmds.objectType(connection) != 'hyperLayout':
                    real_connections.append(connection)
            LOGGER.info(
                '{}real_connections ({}): {}'
                .format(SPACE * 2, len(real_connections), real_connections))
            if not real_connections:
                ghost_shapes.append(shape)
        else:
            ghost_shapes.append(shape)
    if ghost_shapes:
        LOGGER.info('ghost_shapes:')
        for ghost_shape in ghost_shapes:
            LOGGER.info('{}- {}'.format(SPACE, ghost_shape))
    else:
        LOGGER.info('No ghost_shape found.')
    return ghost_shapes


def get_deformable_items():
    deformable_items = []
    items = maya.cmds.ls(type=DEFORMABLE_TYPES)
    for item in items:
        transforms = maya.cmds.listRelatives(item, parent=True)
        if len(transforms) != 1:
            raise IndexError('Unexpected amount of transforms')
        transform = transforms[0]
        if transform not in deformable_items:
            deformable_items.append(transform)
    if not deformable_items:
        LOGGER.info('No deformable item in the scene.')
    return deformable_items


def get_items_ghost_shapes(items=[]):
    items_ghost_shapes = []
    if not items:
        LOGGER.info(
            'No item provided, using the entire scene ({} items)...'
            .format(items))
        items = get_deformable_items()
    if items:
        for item in items:
            LOGGER.info('item: {}'.format(item))
            ghost_shapes = get_ghost_shapes(item)
            if ghost_shapes:
                items_ghost_shapes.extend(ghost_shapes)
    return items_ghost_shapes


def shape_from_vertices(
        transform_ref=None, components_selection=None,
        delete_original_shapes=False):

    logger = logging.getLogger('shape_from_vertices')
    logger.setLevel(logging.INFO)

    if maya.cmds.objExists(transform_ref) == 0:
        message = (
            "Error: transform_ref '{}' doesn't exist".format(transform_ref))
        logger.error(message)
        raise RuntimeError(message)

    logger.debug('components_selection:')
    for component in components_selection:
        logger.debug('{}- {}'.format(SPACE, component))

    vertices = components_selection
    auto_convert_to_vertices = 0

    if auto_convert_to_vertices:
        logger.debug('Converting component selection to vertices...')
        vertices = maya.cmds.polyListComponentConversion(
            components_selection, fe=True, fv=True, fuv=True, ff=True, tv=True)

        logger.debug('vertices:')
        for vertex in vertices:
            print '{}- {}'.format(SPACE, vertex)

    logger.debug('Getting vertices position...')
    vertices_position = []
    vtx = 0
    for vertex in vertices:
        logger.debug('{}- {}'.format(SPACE, vertex))
        vertex_position = maya.cmds.xform(vertex, q=True, ws=True, t=True)
        logger.debug("{}vertex_position: {}".format(SPACE, vertex_position))
        vertices_position.append(vertex_position)
        vtx += 1

    logger.debug('vertices_position: ')
    for vp in vertices_position:
        logger.debug('{}- {}'.format(SPACE, vp))

    create_curve = 1
    if create_curve:
        new_crv = maya.cmds.curve(p=vertices_position, d=1, name='curve_tmp')
        new_crv = maya.cmds.parent(new_crv, transform_ref, r=True)
        new_crv_transform = new_crv[0]

    create_locators = 0
    for i in range(0, len(vertices_position)):
        print "i: {}".format(i)
        print 'vertices_position: {}'.format(vertices_position)

        position = vertices_position[i]
        print "position: {}".format(position)

        if create_locators:
            null = maya.cmds.group(em=True, n="null_tmp_{}".format(i))
            maya.cmds.xform(null, ws=True, t=vertices_position[i])

        if create_curve:
            curve_point = '{}.cv[{}]'.format(new_crv_transform, i)
            print "curve_point: {}".format(curve_point)
            maya.cmds.xform(curve_point, ws=True, t=position)

    # Get Existing ref shapes
    ref_shapes = maya.cmds.listRelatives(transform_ref, shapes=True)
    color_index = 0
    for ref_shape in ref_shapes:
        color_index = maya.cmds.getAttr('{}.overrideColor'.format(ref_shape))
        logger.debug("{}color_index: {}".format(SPACE, color_index))
        if delete_original_shapes:
            logger.debug("{}Deletting '{}'...".format(SPACE * 2, ref_shape))
            maya.cmds.delete(ref_shape)

    maya.cmds.scale(
        1, 1.1, 1.1, '{}.cv[*]'.format(new_crv_transform), relative=True)

    new_crv_shapes = maya.cmds.listRelatives(new_crv_transform, shapes=True)
    for shape in new_crv_shapes:

        logger.debug("{}Setting overrideEnabled to 1...".format(SPACE))
        maya.cmds.setAttr('{}.overrideEnabled'.format(shape), 1)

        logger.debug(
            "{}Applying index '{}' to shape '{}'...".format(
                SPACE, color_index, shape))
        maya.cmds.setAttr('{}.overrideColor'.format(shape), color_index)

        maya.cmds.parent(shape, transform_ref, r=True, s=True)


def add_shape_to_item(
        item, ref_shape_item, replace_shape=False, scale=(1, 1, 1)):
    maya.cmds.undoInfo(openChunk=True)
    logger = logging.getLogger('add_shape_to_item')
    logger.setLevel(logging.INFO)
    logger.debug(
        "Adding ref_shape_item's '{}' shapes to item '{}'..."
        .format(ref_shape_item, item))
    shapes = get_shapes(item)
    ref_duplicate = maya.cmds.duplicate(ref_shape_item, rr=True, rc=True)[0]
    ref_shapes = get_shapes(ref_duplicate)

    color_indexes = []
    if shapes:
        for shape in shapes:
            color_index = maya.cmds.getAttr('{}.overrideColor'.format(shape))
            if color_index not in color_indexes:
                color_indexes.append(color_index)
        if replace_shape:
            maya.cmds.delete(shapes)

    for i, ref_shape in enumerate(ref_shapes):
        logger.debug(
            "{}Parenting ref_shape '{}' to item '{}'..."
            .format(SPACE, ref_shape, item))
        ref_shape = maya.cmds.parent(ref_shape, item, r=True, s=True)[0]
        if i < len(color_indexes):
            maya.cmds.setAttr(
                '{}.overrideColor'.format(ref_shape), color_indexes[i])

    maya.cmds.delete(ref_duplicate)
    maya.cmds.undoInfo(closeChunk=True)


def add_shape_to_items(items, ref_shape_item, replace_shape=False):
    maya.cmds.undoInfo(openChunk=True)
    for item in items:
        add_shape_to_item(item, ref_shape_item, replace_shape=replace_shape)
    maya.cmds.delete(ref_shape_item)
    maya.cmds.undoInfo(closeChunk=True)


def add_locator_shape(item):
    '''
    Adds a locator shape to the given item (should be a transform)
    '''
    LOGGER.debug("Adding locator shape to item {}...".format(item))
    locator = maya.cmds.spaceLocator()

    locator_shape = maya.cmds.listRelatives(locator, shapes=True)
    new_name = '{}_loc_shape'.format(item)
    locator_shape = maya.cmds.rename(locator_shape, new_name)
    LOGGER.debug('locator_shape: {}'.format(locator_shape))
    maya.cmds.parent(locator_shape, item, r=True, s=True)

    # Delete locator transform
    maya.cmds.delete(locator)
    return True


def add_locator_shape_to_items(items=None):
    '''
    If no items are provided, then the current selection will be used
    '''
    if not items:
        items = maya.cmds.ls(sl=True)
    maya.cmds.undoInfo(openChunk=True)
    for item in items:
        add_locator_shape(item)

    maya.cmds.select(items, replace=True)
    maya.cmds.undoInfo(closeChunk=True)
    return True


def display_shape(item, state=False):
    if not item:
        print "Please provide an item to hide"
        return False
    shapes = maya.cmds.listRelatives(item, shapes=True)
    LOGGER.info('shapes: {}'.format(shapes))
    for shape in shapes:
        action = 'Hiding'
        if state:
            action = 'Showing'
        LOGGER.info("{} shape '{}'...".format(action, shape))
        maya.cmds.setAttr('{}.visibility'.format(shape), state)
    return True


def display_shapes(items, state=False):
    if not items:
        print "Please provide at least one item to hide"
        return False
    for item in items:
        display_shape(item=item, state=state)
    return True


def get_object_of_type():
    return


def get_object_sets_from_selection():
    return maya.cmds.ls(sl=True, type='objectSet')


def toggle_shapes_from_set_visibility(selected_set=None, state=False):
    if not selected_set:
        selected_sets = maya.cmds.ls(sl=True, type='objectSet')
        if not selected_sets:
            print "Please provide a set to hide members shapes"
            return False

    success = True
    for selected_set in selected_sets:
        items = maya.cmds.sets(selected_set, query=True)
        if type(items) is list:
            success = display_shapes(items=items, state=state)
        elif type(items) is unicode or type(items) is str:
            success = display_shapes(items=items, state=state)
        else:
            print "Unrecognized items {}".format(items)
    return success


def hide_shapes_from_set(selected_set=None):
    return toggle_shapes_from_set_visibility(
        selected_set=selected_set, state=False)


def show_shapes_from_set(selected_set=None):
    return toggle_shapes_from_set_visibility(
        selected_set=selected_set, state=True)


def get_geometry_nearest_uv(input_geometry, item_ref_position):
    LOGGER = logging.getLogger('{}.get_geometry_nearest_uv'.format(__name__))
    # Get input_surface's shape (taking only shape 0, ignoring every other
    # potential shape)
    if maya.cmds.objectType(input_geometry) == 'transform':
        input_shape = maya.cmds.listRelatives(input_geometry, shapes=True)[0]
    else:
        input_shape = input_geometry
    shape_type = maya.cmds.objectType(input_shape)
    LOGGER.info('shape_type: {}'.format(shape_type))

    # Create a closestPointOn'Geometry' node
    if shape_type == 'nurbsSurface':
        shape_output_attr = '{}.worldSpace[0]'.format(input_shape)
        closest_point_node = maya.cmds.createNode(
            'closestPointOnSurface', n='tmp_closest_point_on_surface')
        input_geo_attr = '{}.inputSurface'.format(closest_point_node)
    elif shape_type == 'mesh':
        shape_output_attr = '{}.worldMesh[0]'.format(input_shape)
        closest_point_node = maya.cmds.createNode(
            'closestPointOnMesh', n='tmp_closest_point_on_mesh')
        input_geo_attr = '{}.inMesh'.format(closest_point_node)
    elif shape_type == 'loft':
        shape_output_attr = '{}.outputSurface'.format(input_shape)
        closest_point_node = maya.cmds.createNode(
            'closestPointOnSurface', n='tmp_closest_point_on_surface')
        input_geo_attr = '{}.inputSurface'.format(closest_point_node)

    # Connect input_position into closestPointOnSurface node inPosition attr
    input_world_position = maya.cmds.xform(
        item_ref_position, query=True, ws=True, t=True)
    LOGGER.info('input_world_position: {}'.format(input_world_position))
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
    # maya.cmds.delete(closest_point_node)
    LOGGER.info('UV output: {}'.format(output))

    # Return the output UV values
    return output


def get_shapes_from_set(set_name):
    '''
    get a list of the shapes
    '''

    item_type = maya.cmds.objectType(set_name)
    if item_type != 'objectSet':
        raise TypeError(
            "Object '{}'  (type: '{}') is not an 'objectSet'!"
            .format(set_name, item_type))

    set_members = maya.cmds.sets(set_name, q=True)
    shapes = []
    if set_members:
        for item in set_members:
            shapes.extend(maya.cmds.listRelatives(item, ad=True, shape=True))

    LOGGER.info('shapes:')
    for shape in shapes:
        LOGGER.info('    - {}'.format(shape))
    return shapes


def set_smooth_level(shape, smooth_level):
    '''
    set smooth level
    '''

    sub_shapes = maya.cmds.ls(shape, sn=True)
    for sub_shape in sub_shapes:
        if maya.cmds.objExists(sub_shape):
            if smooth_level > 3:
                LOGGER.debug(
                    "{}Warning: Smooth level is too high, clamping to 3"
                    .format(SPACE * 4))
                smooth_level = 3

            LOGGER.debug("{}sub_shape: '{}'".format(SPACE * 3, sub_shape))
            LOGGER.debug("{}smooth_level: {}".format(SPACE * 3, smooth_level))

            maya.cmds.setAttr('{}.smoothLevel'.format(sub_shape, smooth_level))
            # cmds.setAttr(sub_shape+'.useSmoothPreviewForRender', 0)


def optimize_smooth(items):
    '''
    optimize smooth
    '''
    if items:
        for item in items:
            shapes = []
            if maya.cmds.objectType(item) == "transform":
                LOGGER.debug(
                    "{}Getting '{}' 's shapes...".format(SPACE * 4, item))
                shapes = maya.cmds.listRelatives(item, c=True, s=True)
            else:
                shapes = items

            LOGGER.debug("shapes: ".format(SPACE * 3))
            for shape in shapes:
                LOGGER.debug('{}- {}'.format(SPACE * 4, shape))

            if shapes:
                for shape in shapes:
                    if maya.cmds.objectType(shape) == "mesh":
                        LOGGER.debug(
                            "{}optimizing shape '{}'..."
                            .format(SPACE * 6, shape))
                        set_smooth_level(shape, 1)
    else:
        LOGGER.debug('{}No item given.'.format(SPACE * 6))


def get_shape_atomic_components(shape):
    logger = logging.getLogger('get_shape_atomic_components')
    logger.setLevel(logging.INFO)

    shapes_dict = {
        'mesh': 'vtx[*]',
        'lattice': 'pt[*][*][*]',
        'nurbsCurve': 'cv[*]'
    }
    shape_type = maya.cmds.objectType(shape)
    logger.debug('shape_type: {}'.format(shape_type))
    if shape_type not in shapes_dict:
        logger.warning("Unrecognized shape_type: '{}'".format(shape_type))
        return []
    component_name = shapes_dict.get(shape_type)
    logger.debug('component_name: {}'.format(component_name))
    if not component_name:
        logger.info(
            '{}Warning: No component_name could be found'.format(SPACE))
        return []

    pattern = '{}.{}'.format(shape, component_name)
    logger.debug('pattern: {}'.format(pattern))

    atomic_components = maya.cmds.ls(pattern, fl=True)
    logger.debug('atomic_components: {}'.format(atomic_components))
    return atomic_components


def get_atomic_components(items):
    '''
    returns a list of atomic components:
        - vertices (mesh),
        - lattice points (lattice),
        - control vert (nurbs)
    from selected items (which can be components or objects)
    '''
    # Convert Items into vertices
    logger = logging.getLogger('get_atomic_components')
    logger.setLevel(logging.INFO)

    stored_selection = maya.cmds.ls(sl=True)

    atomic_components = []
    for item in items:
        logger.debug('item: {}'.format(item))
        if '.' in item:
            maya.cmds.select(item, replace=True)
            if '.e' in item or '.f' in item:
                maya.mel.eval('ConvertSelectionToVertices;')
            atomic_components.extend(maya.cmds.ls(sl=True, fl=True))
            maya.cmds.select(clear=True)
        else:
            object_type = maya.cmds.objectType(item)
            logger.debug('object_type: {}'.format(object_type))
            if object_type in ('transform', 'joint'):
                shapes = maya.cmds.listRelatives(
                    item, shapes=True, fullPath=True)
                for shape in shapes:
                    atomic_components.extend(
                        get_shape_atomic_components(shape))
            else:
                atomic_components.extend(get_shape_atomic_components(item))

    # logger.debug('Selecting items ({})...'.format(items))
    # maya.cmds.select(items, replace=True)
    # maya.mel.eval('ConvertSelectionToVertices;')
    # vertices = maya.cmds.ls(sl=True, fl=True)
    logger.debug('atomic_components ({}):'.format(len(atomic_components)))
    for component in atomic_components:
        logger.debug('{}- {}'.format(SPACE, component))

    # Remove duplicates
    atomic_components_set = set(atomic_components)
    atomic_components_list = list(atomic_components_set)

    maya.cmds.select(stored_selection, replace=True)

    return atomic_components_list


def rotate_shapes(item, rotation=(0, 0, 0)):
    components = get_atomic_components([item])
    maya.cmds.xform(components, rotation=rotation)


def scale_shapes(item, scale=(1, 1, 1)):
    components = get_atomic_components([item])
    # maya.cmds.xform(components, scale=scale)
    maya.cmds.select(clear=True)
    maya.cmds.scale(scale[0], scale[1], scale[2], components)
