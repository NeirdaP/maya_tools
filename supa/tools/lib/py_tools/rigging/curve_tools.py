import copy
import logging
import maya.cmds
from supa.tools.lib.py_tools.maya import shapes as maya_shapes
from . import shapes_lib_manager
reload(maya_shapes)
reload(shapes_lib_manager)


SPACE = ' ' * 4


def copy_cv_position(curves):
    '''
        Copy cv position from source curve to cvs of dest curve, applying a
        base_offset calculated from the distance between each curve's cv[0]
    '''

    message = (
        'Please select two curves with the same amount of CV points first.')
    if len(curves) != 2:
        logging.error(message)
        return False

    src_crv, dest_crv = curves
    logging.info('src_crv: {}'.format(src_crv))
    logging.info('dest_crv: {}'.format(dest_crv))

    src_cvs = maya.cmds.ls('{}.cv[*]'.format(src_crv), flatten=True)
    dest_cvs = maya.cmds.ls('{}.cv[*]'.format(dest_crv), flatten=True)

    if len(src_cvs) != len(dest_cvs):
        logging.error(message)
        return False

    maya.cmds.undoInfo(openChunk=True)
    try:
        base_offset = None
        for src_cv, dest_cv in zip(src_cvs, dest_cvs):
            logging.info('{}src_cv: {}'.format(SPACE, src_cv))
            logging.info('{}dest_cv: {}'.format(SPACE, dest_cv))

            logging.info(
                '{}Calculating source_position from src_cv...'.format(
                    SPACE * 2))
            source_position = maya.cmds.xform(src_cv, q=True, os=True, t=True)
            logging.info('{}source_position: {}'.format(SPACE * 2, source_position))
            if base_offset is None:
                logging.info('{}Calculating base_offset...'.format(SPACE * 3))
                dest_position = maya.cmds.xform(dest_cv, q=True, os=True, t=True)
                base_offset = []
                for s_pos, d_pos in zip(source_position, dest_position):
                    base_offset.append(d_pos - s_pos)
                logging.info('{}base_offset: {}'.format(SPACE * 4, base_offset))
            maya.cmds.xform(
                dest_cv,
                os=True,
                t=[src + o for src, o in zip(source_position, base_offset)])
    finally:
        maya.cmds.undoInfo(closeChunk=True)


def curve_from_vertices(
        transform_ref=None, components_selection=None,
        delete_original_shapes=False):
    '''
        old: shape_from_vertices
    '''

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


def set_lib_curve_direction(transform, direction):
    maya_shapes.rotate_shapes(
        item=transform,
        rotation=shapes_lib_manager.ROTATION_DICT.get(direction, (0, 0, 0)))


def build_curve(
        curve_script={}, replace_existing=False, direction=(0, 1, 0),
        scale=(1, 1, 1), name='', suffix='scripted#'):
    '''
    transform = ''

    # Get matching_name item

    '''
    maya.cmds.undoInfo(openChunk=True)
    root_transform = ''
    try:

        logger = logging.getLogger('build_curve')
        logger.setLevel(logging.INFO)

        logger.debug('{}direction: {}'.format(SPACE, direction))

        if not curve_script:
            logger.error('Please provide a curve_script.')

        logger.debug(
            '{}curve_script: {} ({})'
            .format(SPACE, curve_script, type(curve_script)))

        for item_name, shape_dicts in curve_script.iteritems():
            logger.debug('{}item_name: {}'.format(SPACE * 2, item_name))
            logger.debug(
                '{}shape_dicts: {} (type: {})'
                .format(SPACE * 2, shape_dicts, type(shape_dicts)))
            if not shape_dicts:
                logger.debug(
                    "{}Item '{}' has no shape dict associated and will be "
                    "ignored."
                    .format(SPACE * 3, item_name))
                continue

            # Create Root Transform
            root_name = str(item_name)
            if name:
                root_name = str(name)

            if suffix:
                root_name = '_'.join((root_name, suffix))
            root_transform = maya.cmds.createNode('transform', name=root_name)
            logger.debug(
                '{}root_transform: {}'.format(SPACE * 2, root_transform))
            for shape_dict in shape_dicts:
                # Create new curve from script
                # pprint.pprint(shape_dict)
                logger.debug('{}shape_dict: {}'.format(SPACE * 3, shape_dict))
                fresh_dict = copy.deepcopy(shape_dict)

                # Mirror ------------------------------------------------------
                if scale != (1, 1, 1):
                    points = fresh_dict.get('point')
                    logger.debug(
                        '{}points: {}'.format(SPACE * 4, points))
                    scaled_points = []
                    for point in points:
                        x, y, z = point
                        sx, sy, sz = scale
                        scaled_values = [x * sx, y * sy, z * sz]
                        scaled_points.append(scaled_values)
                    logger.debug(
                        '{}scaled_points: {}'.format(SPACE * 4, scaled_points))

                    fresh_dict['point'] = scaled_points
                    logger.debug(
                        '{}Updated shape dict with scaled points.'
                        .format(SPACE * 3))
                    logger.debug(
                        '{}fresh_dict: {}'.format(SPACE * 4, fresh_dict))
                # -------------------------------------------------------------
                logger.debug('maya.cmds.curve(**{})'.format(fresh_dict))

                transform = maya.cmds.curve(**fresh_dict)
                if name:
                    logger.debug(
                        "A 'name' argument has been provided ('{}')."
                        .format(SPACE * 4, name))
                    logger.debug(
                        "Renaming transform ('{}'), into name ('{}')".format(
                            SPACE * 4, transform, name))
                    transform = maya.cmds.rename(transform, name)
                logger.debug("transform: '{}'".format(transform))

                set_lib_curve_direction(transform, direction)

                # Parent transform's shape(s) to root_transform
                # Get shapes
                shapes = maya.cmds.listRelatives(transform, shapes=True)
                plural = ''
                shapes_amount = len(shapes)
                if shapes_amount > 1:
                    plural = 's'
                logger.debug(
                    '{}{} shape{} found...'
                    .format(SPACE * 5, shapes_amount, plural))
                if shapes:
                    logger.debug(
                        '{}Parenting shapes ({}) to matching_name ({})...'
                        .format(SPACE * 6, shapes, root_transform))
                    maya.cmds.parent(shapes, root_transform, s=True, r=True)
                    maya.cmds.delete(transform)
    finally:
        maya.cmds.undoInfo(closeChunk=True)

    return root_transform
