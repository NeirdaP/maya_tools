import logging
import maya.cmds
import pprint
import copy
from supa.tools.lib.py_tools.maya import shapes as maya_shapes


SPACE = ' ' * 4


def script_curve(curve_item, store_shape_name=False, suffix='scripted'):
    '''
    Returns a list of dictionnaries to pass as arguments to recreate the same
    shape(s) as the given curve_item
    '''

    logger = logging.getLogger(':')
    logger.setLevel(logging.INFO)

    # Check if given curve_item exists
    if not maya.cmds.objExists(curve_item):
        logger.error("Given curve_item '{}' does not exist".format(curve_item))
        return None
    # --------------------------------------------------------------------------

    # Get curve_item shapes
    shapes = maya.cmds.listRelatives(curve_item, shapes=True, fullPath=True)

    if not shapes:
        logger.error("Given curve_item '{}' has no shape".format(curve_item))
        return None
    logger.debug('shapes:')
    for shape in shapes:
            logger.debug('{}- {}'.format(SPACE, shape))
    # --------------------------------------------------------------------------

    shape_dicts = []
    for shape in shapes:
        # Check if given curve_item is a nurbs curve object -------------------
        if not maya.cmds.objectType(shape) == 'nurbsCurve':
            logger.error(
                "shape '{}' is not of nurbsCurve type ({})"
                .format(shape, maya.cmds.objectType(shape)))
            pass
        # ----------------------------------------------------------------------

        # Get shape's CVs -----------------------------------------------------
        logger.debug('{}Get shape_cvs...'.format(SPACE * 2))
        shape_cvs = maya.cmds.ls(
            '{}.cv[*]'.format(shape), sn=True, fl=True)
        logger.debug('{}shape_cvs:'.format(SPACE * 3))
        for shape_cv in shape_cvs:
            logger.debug('{}- {}'.format(SPACE * 4, shape_cv))
        # ----------------------------------------------------------------------

        # Get shape's form ----------------------------------------------------
        logger.debug('{}Get periodic state...'.format(SPACE * 2))
        form = maya.cmds.getAttr('{}.form'.format(shape))
        logger.debug('{}form: {}'.format(SPACE * 3, form))

        periodic = False
        if form:
            periodic = True
        logger.debug('{}periodic: {}'.format(SPACE * 3, periodic))
        # ----------------------------------------------------------------------

        # Get shape's degree --------------------------------------------------
        logger.debug('{}Get degree...'.format(SPACE * 2))
        degree = maya.cmds.getAttr('{}.degree'.format(shape))
        logger.debug('{}degree: {}'.format(SPACE * 3, degree))
        # ----------------------------------------------------------------------

        # Get points --------------------------------------------------
        logger.debug('{}Get points...'.format(SPACE * 2))
        cv_amount = len(shape_cvs)
        max_cvs = int(cv_amount)
        if periodic:
            max_cvs = cv_amount + degree
        points = []
        for i in range(max_cvs):
            logger.debug('{}i: {}/{}'.format(SPACE * 3, i, max_cvs))
            n = int(i)
            if i > cv_amount - 1:
                n = i - cv_amount
            logger.debug('{}n: {}/{}'.format(SPACE * 3, n, max_cvs))
            cv = shape_cvs[n]
            points.append(maya.cmds.xform(cv, q=True, ws=True, t=True))
            logger.debug('')
        logger.debug('{}points:'.format(SPACE * 3))
        for point in points:
            logger.debug('{}- {}'.format(SPACE * 4, point))
        # ----------------------------------------------------------------------

        # Get knots_list --------------------------------------------------
        logger.debug('{}Get knots...'.format(SPACE * 2))

        knot_offset = 0
        if periodic:
            knot_offset -= (degree - 1)
        logger.debug('{}knot_offset: {}'.format(SPACE * 3, knot_offset))

        points_amount = len(points)
        knots_end = points_amount + (degree - 1)
        logger.debug('{}knots_end: {}'.format(SPACE * 3, knots_end))

        knots = []
        for i in range(knots_end):
            if not periodic:
                if i < degree:
                    k = 0
                elif i > knots_end - degree:
                    pass
                else:
                    k += 1
            else:
                k = i + knot_offset
            logger.debug('{}k: {}'.format(SPACE * 4, k))
            knots.append(k)
        logger.debug('{}knots:'.format(SPACE * 3))
        for knot in knots:
            logger.debug('{}- {}'.format(SPACE * 4, knot))

        # ---------------------------------------------------------------------

        # Build name ----------------------------------------------------------
        name = '_'.join((shape, suffix))

        shape_dict = {}
        shape_dict[str('degree')] = degree
        shape_dict[str('periodic')] = periodic
        shape_dict[str('point')] = points
        shape_dict[str('knot')] = knots
        if store_shape_name:
            shape_dict[str('name')] = name
        # ----------------------------------------------------------------------
        shape_dicts.append(shape_dict)

    return {curve_item: shape_dicts}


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
                    "{}Item '{}' has no shape dict associated and will be ignored."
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

                # Mirror ----------------------------------------------------------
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
                # -----------------------------------------------------------------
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

                if direction == (0, 0, 1):
                    maya_shapes.rotate_shapes(transform, rotation=(90, 0, 0))
                elif direction == (1, 0, 0):
                    maya_shapes.rotate_shapes(transform, rotation=(0, 0, -90))
                elif direction == (0, 0, -1):
                    maya_shapes.rotate_shapes(transform, rotation=(-90, 0, 0))
                elif direction == (-1, 0, 0):
                    maya_shapes.rotate_shapes(transform, rotation=(0, 0, 90))
                elif direction == (0, -1, 0):
                    maya_shapes.rotate_shapes(transform, rotation=(180, 0, 0))
                else:
                    maya_shapes.rotate_shapes(transform, rotation=(0, 0, 0))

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


def generate_test_curves():
    # This command creates a curve with five control vertices,
    # with a knot vector. Notice that there must be
    # (number of CVs + degree - 1) knots and that the knot
    # vector must be non-decreasing.
    maya.cmds.curve(
        p=[(0, 0, 0), (3, 5, 6), (5, 6, 7), (9, 9, 9), (12, 10, 2)],
        k=[0, 0, 0, 1, 2, 2, 2])

    # This command creates a closed (or "periodic") curve with
    # four distinct CVs. You must specify a knot vector when the
    # "-per" flag is used. Notice that the first "degree" points
    # are the same as the last "degree" points (ie. the first three
    # points are the same as the last three points). Notice also
    # that the knot spacing between the first "degree" knots must
    # be the same as the spacing between the last "degree" knots
    # (ie. the space between the 1st and 2nd knots is the same as
    # the space between the 7th and 8th knots, and the space between
    # the 2nd and 3rd knots is the same as the space between the
    # 8th and 9th knots). There must be space between the first
    # "degree" knots, unlike the previous example, where the first
    # "degree" knots are the same.
    maya.cmds.curve(
        per=True,
        p=[
            (0, 0, 0), (3, 5, 6), (5, 6, 7), (9, 9, 9), (0, 0, 0), (3, 5, 6),
            (5, 6, 7)],
        k=[-2, -1, 0, 1, 2, 3, 4, 5, 6]
    )
